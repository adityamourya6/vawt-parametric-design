"""Constrained Bayesian optimisation over the approved helical design parameters.

Evaluator-agnostic: an evaluator is any callable(geometry: dict, params: dict) -> dict with keys
'objective' (float, larger is better) and 'valid' (bool), plus free-form 'details'. Nothing here
claims aerodynamic validity; that belongs to the evaluator, which must be qualified separately
(see output/ordering_test/20261121/PREREGISTRATION.md) before results are used for design choice.

Pipeline per candidate:
  unit-cube point -> parameters (approved bounds) -> design dict -> aero.geometry.export_geometry
  -> geometry gate (sections valid, sampled outer radius <= approved envelope) -> evaluator.
Every evaluation is appended to a JSON-lines log; a run resumes from its log.
Final candidates must still pass the native CAD build and exact envelope check (not done here).
"""
import hashlib
import json
import math
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm, qmc

BOUNDS_FILE = Path('designs/approved_parameter_bounds.json')
CONTINUOUS = ('guide_radius_mm', 'total_twist_deg', 'twist_distribution', 'chord_scale', 'thickness_ratio_multiplier')


class Space:
    """Unit-cube encoding of the 5 continuous parameters plus blade count (one extra dimension, rounded)."""

    def __init__(self, bounds_file=BOUNDS_FILE, blade_counts=None):
        spec = json.loads(Path(bounds_file).read_text())
        self.spec = spec
        self.bounds = [tuple(spec['parameters'][k]['bounds']) for k in CONTINUOUS]
        self.blade_counts = list(blade_counts or spec['parameters']['blade_count']['allowed'])
        self.dim = len(CONTINUOUS)+(1 if len(self.blade_counts) > 1 else 0)
        self.height_mm = spec['fixed_height_mm']
        self.radius_limit_mm = spec['outer_radius_limit_mm']

    def decode(self, u):
        u = np.clip(np.asarray(u, float), 0., 1.)
        p = {k: lo+(hi-lo)*float(x) for k, (lo, hi), x in zip(CONTINUOUS, self.bounds, u)}
        if len(self.blade_counts) > 1:
            i = min(int(u[-1]*len(self.blade_counts)), len(self.blade_counts)-1)
            p['blade_count'] = self.blade_counts[i]
        else:
            p['blade_count'] = self.blade_counts[0]
        return p

    def encode(self, p):
        u = [(p[k]-lo)/(hi-lo) for k, (lo, hi) in zip(CONTINUOUS, self.bounds)]
        if len(self.blade_counts) > 1:
            u.append((self.blade_counts.index(p['blade_count'])+.5)/len(self.blade_counts))
        return np.array(u)

    def design(self, p, name):
        return {'schema_version': 1, 'name': name, 'height_mm': float(self.height_mm), 'top_global_angle_deg': 75.0,
                'outer_radius_limit_mm': self.radius_limit_mm, 'parameters': dict(p)}


def geometry_gate(space, params, name):
    """Return (geometry or None, reason). Cheap Python screen; not a native CAD validation."""
    from aero.geometry import export_geometry
    try:
        geometry = export_geometry(space.design(params, name))
    except Exception as error:   # invalid section/law for these parameters
        return None, f'export_failed: {type(error).__name__}: {str(error)[:160]}'
    r_mm = 1000*geometry['reference_geometry']['radius_m']
    if r_mm > space.radius_limit_mm:
        return None, f'outer_radius {r_mm:.3f} mm > limit {space.radius_limit_mm:.3f} mm (sampled)'
    return geometry, 'ok'


class Log:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.rows = [json.loads(l) for l in self.path.read_text().splitlines()] if self.path.exists() else []

    def append(self, row):
        self.rows.append(row)
        with self.path.open('a') as f:
            f.write(json.dumps(row)+'\n')


def _gp(X, y):
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
    kernel = ConstantKernel(1.)*Matern(length_scale=np.full(X.shape[1], .3), length_scale_bounds=(1e-2, 10.), nu=2.5) \
        + WhiteKernel(1e-4, (1e-8, 1e-1))
    return GaussianProcessRegressor(kernel, normalize_y=True, n_restarts_optimizer=4, random_state=0).fit(X, y)


def _feasibility(X, ok):
    """P(feasible) from a GP classifier; constant 1 when no failure has been seen."""
    if ok.all() or not ok.any():
        return lambda Z: np.full(len(Z), 1. if ok.all() else .5)
    from sklearn.gaussian_process import GaussianProcessClassifier
    from sklearn.gaussian_process.kernels import Matern
    clf = GaussianProcessClassifier(Matern(length_scale=.3, nu=2.5), random_state=0).fit(X, ok.astype(int))
    return lambda Z: clf.predict_proba(Z)[:, 1]


def expected_improvement(mu, sigma, best, xi=.01):
    sigma = np.maximum(sigma, 1e-12)
    z = (mu-best-xi)/sigma
    return (mu-best-xi)*norm.cdf(z)+sigma*norm.pdf(z)


def propose(space, rows, seed):
    X = np.array([r['u'] for r in rows])
    ok = np.array([r['feasible'] and r['valid'] for r in rows])
    y = np.array([r['objective'] for r in rows if r['feasible'] and r['valid']])
    gp = _gp(X[ok], y)
    pfeas = _feasibility(X, ok)
    best = y.max()

    def acq(Z):
        mu, sd = gp.predict(np.atleast_2d(Z), return_std=True)
        return expected_improvement(mu, sd, best)*pfeas(np.atleast_2d(Z))
    cand = qmc.Sobol(space.dim, scramble=True, seed=seed).random(2048)
    scores = acq(cand)
    starts = cand[np.argsort(scores)[-5:]]
    best_u, best_a = starts[-1], scores.max()
    for s in starts:
        res = minimize(lambda z: -acq(z)[0], s, bounds=[(0, 1)]*space.dim, method='L-BFGS-B')
        if -res.fun > best_a:
            best_u, best_a = res.x, -res.fun
    return np.clip(best_u, 0, 1), float(best_a)


def optimise(evaluator, log_path, budget=40, n_initial=None, seed=0, space=None, evaluator_id='unnamed',
             gate=geometry_gate):
    """Run (or resume) constrained BO. Returns the log rows."""
    space = space or Space()
    log = Log(log_path)
    n_initial = n_initial or 2*space.dim+2
    initial = qmc.Sobol(space.dim, scramble=True, seed=seed).random(int(2**math.ceil(math.log2(n_initial))))[:n_initial]
    while len(log.rows) < budget:
        k = len(log.rows)
        feasible_valid = sum(r['feasible'] and r['valid'] for r in log.rows)
        if k < n_initial or feasible_valid < 3:
            u, acq, phase = initial[k % n_initial] if k < n_initial else qmc.Sobol(space.dim, seed=seed+k).random(1)[0], None, 'initial'
        else:
            u, acq, phase = *propose(space, log.rows, seed+k), 'bayes'
        params = space.decode(u)
        name = 'bo_'+hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()[:10]
        started = time.time()
        geometry, reason = gate(space, params, name)
        row = {'index': k, 'phase': phase, 'u': [float(x) for x in u], 'params': params, 'name': name,
               'acquisition': acq, 'feasible': geometry is not None, 'gate_reason': reason,
               'evaluator': evaluator_id, 'valid': False, 'objective': None, 'details': None}
        if geometry is not None:
            try:
                out = evaluator(geometry, params)
                row.update(valid=bool(out['valid']) and math.isfinite(out['objective']),
                           objective=float(out['objective']), details=out.get('details'))
            except Exception as error:
                row['details'] = {'evaluator_error': f'{type(error).__name__}: {str(error)[:200]}'}
        row['wall_s'] = time.time()-started
        log.append(row)
    return log.rows


def best(rows):
    good = [r for r in rows if r['feasible'] and r['valid']]
    return max(good, key=lambda r: r['objective']) if good else None


def standin_evaluator(geometry, params):
    """NON-PHYSICAL test function for exercising the loop only (smooth, one interior optimum)."""
    target = {'guide_radius_mm': 120., 'total_twist_deg': 110., 'twist_distribution': .1,
              'chord_scale': .95, 'thickness_ratio_multiplier': 1.05}
    scale = {'guide_radius_mm': 20., 'total_twist_deg': 60., 'twist_distribution': .8,
             'chord_scale': .4, 'thickness_ratio_multiplier': .4}
    d = sum(((params[k]-target[k])/scale[k])**2 for k in target)
    value = math.exp(-4*d)+(.02 if params['blade_count'] == 3 else 0.)
    return {'objective': value, 'valid': True, 'details': {'standin': True, 'physical': False}}
