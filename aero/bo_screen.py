"""Batch Bayesian optimisation on the QBlade screen v2 (plans/SCREEN_AND_CONFIRM.md section 2), one PC, two devices.

Preregistration: output/screening/bo_v2/PREREGISTRATION.md (fixed before any BO design is evaluated).
Objective: screen mean Cp (TSR 1.0/1.25/1.5, amendment A2). UNVALIDATED screen: ranks only.

  python -m aero.bo_screen check          pipeline check: GP leave-one-out model choice + synthetic BO test
  python -m aero.bo_screen run --rounds N  N rounds of q = 2 (device 1 and device 2 in parallel), resumable
  python -m aero.bo_screen summary        combined dataset, best designs, section-3 finalists
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import norm, qmc

from aero import distributed as dist
from aero import optimisation as op

OUT = Path('output/screening/bo_v2')
INIT = Path('distributed/manifest_screen_v2_64_merged.json')
EVALUATOR = 'qblade-screen-v2'
Q = 2
DEVICES = (1, 2)
MIN_DIST = .05          # a proposal closer than this (unit cube) to an evaluated or chosen design is skipped
SPACE = op.Space()


# --- data --------------------------------------------------------------------------------------------------------

def snap(u):
    """Blade count is categorical: put its coordinate at the bin centre so equal designs have equal inputs."""
    return SPACE.encode(SPACE.decode(u))


def rounds():
    return sorted(OUT.glob('round_*/manifest.json'))


def dataset():
    """All screen rows: the 64-design initial set plus every merged BO round."""
    rows = [dict(r, source='sobol64') for r in json.loads(INIT.read_text())['rows']]
    for m in rounds():
        merged = m.with_name('merged.json')
        if merged.exists():
            rows += [dict(r, source=m.parent.name) for r in json.loads(merged.read_text())['rows']]
    return rows


def xy(rows, snapped=True):
    ok = [r for r in rows if r['feasible'] and r['valid']]
    X = np.array([snap(r['u']) if snapped else r['u'] for r in ok])
    return X, np.array([r['objective'] for r in ok]), ok


# --- models compared in the pipeline check ------------------------------------------------------------------------

def gp(X, y, nu=2.5, rbf=False):
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import RBF, ConstantKernel, Matern, WhiteKernel
    base = RBF(np.full(X.shape[1], .3), (1e-2, 10.)) if rbf else Matern(np.full(X.shape[1], .3), (1e-2, 10.), nu=nu)
    k = ConstantKernel(1.)*base+WhiteKernel(1e-4, (1e-8, 1e-1))
    return GaussianProcessRegressor(k, normalize_y=True, n_restarts_optimizer=4, random_state=0).fit(X, y)


MODELS = {'current: Matern 2.5, raw u': (False, dict()),
          'Matern 2.5, snapped blade coordinate': (True, dict()),
          'Matern 1.5, snapped': (True, dict(nu=1.5)),
          'RBF, snapped': (True, dict(rbf=True))}


def loo(X, y, kw):
    mu, sd = np.empty(len(y)), np.empty(len(y))
    for i in range(len(y)):
        k = np.arange(len(y)) != i
        m, s = gp(X[k], y[k], **kw).predict(X[i:i+1], return_std=True)
        mu[i], sd[i] = m[0], s[0]
    z = (y-mu)/sd
    from scipy.stats import spearmanr
    return {'rmse': float(np.sqrt(np.mean((mu-y)**2))), 'spearman': float(spearmanr(mu, y)[0]),
            'coverage_95': float(np.mean(np.abs(z) <= 1.96)), 'mean_abs_z': float(np.mean(np.abs(z)))}


def hartmann6(U):
    a = np.array([1., 1.2, 3., 3.2])
    A = np.array([[10, 3, 17, 3.5, 1.7, 8], [.05, 10, 17, .1, 8, 14], [3, 3.5, 1.7, 10, 17, 8], [17, 8, .05, 10, .1, 14]])
    P = 1e-4*np.array([[1312, 1696, 5569, 124, 8283, 5886], [2329, 4135, 8307, 3736, 1004, 9991],
                       [2348, 1451, 3522, 2883, 5743, 1091], [4047, 8828, 8732, 5743, 1091, 381]])
    U = np.atleast_2d(U)
    return np.array([a@np.exp(-np.sum(A*(u-P)**2, axis=1)) for u in U])   # max 3.32237


def ei(mu, sd, best, xi=.01):
    sd = np.maximum(sd, 1e-12)
    z = (mu-best-xi)/sd
    return (mu-best-xi)*norm.cdf(z)+sd*norm.pdf(z)


class NoCandidate(RuntimeError):
    """All checked candidates failed the gate; carries their gate results so the radius model can be refitted."""
    def __init__(self, rejected):
        super().__init__('no acceptable candidate in the top acquisition list')
        self.rejected = rejected


def propose(X, y, q, seed, kw, accept=lambda u: (True, 'ok'), pvalid=None, n_cand=4096, max_checks=40, hard=None):
    """Kriging believer on EI (x P(periodic) if given). Candidates are ranked by acquisition and taken in order;
    each must pass `accept` (the exact geometry gate) and be >= MIN_DIST from every evaluated or chosen point."""
    X, y = np.asarray(X, float), np.asarray(y, float)
    out, rejected = [], []
    for j in range(q):
        model = gp(X, y, **kw)
        cand = qmc.Sobol(X.shape[1], scramble=True, seed=seed*100+j).random(n_cand)
        local = np.clip(X[np.argsort(-y)[:8]][:, None, :]+np.random.default_rng(seed*100+j).normal(0, .05, (8, 64, X.shape[1])), 0, 1)
        cand = np.array([snap(u) for u in np.vstack([cand, local.reshape(-1, X.shape[1])])])
        if hard is not None:                     # A6.5b: drop candidates the radius model puts outside the limit
            cand = cand[hard(cand)]
        mu, sd = model.predict(cand, return_std=True)
        a = ei(mu, sd, y.max())*(pvalid(cand) if pvalid else 1.)
        pick = None
        checks = 0
        for i in np.argsort(-a):
            u = cand[i]
            if np.min(np.linalg.norm(X-u, axis=1)) < MIN_DIST:
                continue
            if checks == max_checks:
                break
            checks += 1
            ok, why = accept(u)
            if ok:
                pick = (u, float(a[i]), float(mu[i]), float(sd[i]))
                break
            rejected.append({'u': u.tolist(), 'reason': why})
        if pick is None:
            raise NoCandidate(rejected)
        u, av, m, s = pick
        out.append({'u': u.tolist(), 'acquisition': av, 'predicted_mean': m, 'predicted_sd': s})
        X = np.vstack([X, u]); y = np.append(y, m)
    return out, rejected


def check():
    rows = dataset()
    rep = {'label': 'pipeline check before any BO design is evaluated', 'loo': {}}
    for name, (sn, kw) in MODELS.items():
        X, y, _ = xy(rows, snapped=sn)
        rep['loo'][name] = loo(X, y, kw)
        print(name, rep['loo'][name], flush=True)
    cur = rep['loo']['current: Matern 2.5, raw u']['rmse']
    best = min(rep['loo'], key=lambda n: rep['loo'][n]['rmse'])
    chosen = best if rep['loo'][best]['rmse'] < .95*cur else 'current: Matern 2.5, raw u'
    rep['chosen_model'] = chosen
    # synthetic: Hartmann-6 (known max 3.32237), same shape as the real run: 55 Sobol starts, 10 rounds of q = 2,
    # BO vs uniform random with the same budget, 5 seeds.
    sn, kw = MODELS[chosen]
    syn = []
    for s in range(5):
        X0 = qmc.Sobol(6, scramble=True, seed=100+s).random(64)[:55]
        X, y = X0.copy(), hartmann6(X0)
        for r in range(10):
            b, _ = propose(X, y, Q, seed=1000*s+r, kw=kw)
            U = np.array([p['u'] for p in b])
            X, y = np.vstack([X, U]), np.append(y, hartmann6(U))
        R = np.random.default_rng(s).random((20, 6))
        start = hartmann6(X0).max()
        syn.append({'seed': s, 'start_best': float(start), 'bo_best': float(y.max()),
                    'random_best': float(max(start, hartmann6(R).max())), 'optimum': 3.32237})
        print(syn[-1], flush=True)
    rep['synthetic_hartmann6'] = syn
    rep['synthetic_bo_beats_random'] = sum(s['bo_best'] > s['random_best'] for s in syn)
    rep['synthetic_regret_closed_mean'] = float(np.mean([(s['bo_best']-s['start_best'])/(s['optimum']-s['start_best'])
                                                         for s in syn]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'pipeline_check.json').write_text(json.dumps(rep, indent=1)+'\n')
    print(json.dumps({k: rep[k] for k in ('chosen_model', 'synthetic_bo_beats_random', 'synthetic_regret_closed_mean')}))


# --- real BO rounds -----------------------------------------------------------------------------------------------

def gate_accept(u):
    g, why = op.geometry_gate(SPACE, SPACE.decode(u), 'bo_gate_check')
    return g is not None, why


def periodic_classifier(rows):
    feas = [r for r in rows if r['feasible']]
    X = np.array([snap(r['u']) for r in feas])
    ok = np.array([bool(r['valid']) for r in feas])
    return op._feasibility(X, ok)


def outer_radius_mm(r):
    if r['feasible']:
        v = (r.get('details') or {}).get('r_ref_m')
        return 1000*v if v else None
    import re
    m = re.search(r'outer_radius ([\d.]+)', r.get('gate_reason') or '')
    return float(m.group(1)) if m else None


def geometry_classifier(rows):
    """P(sampled outer radius <= limit): quadratic least squares on every known outer radius (leave-one-out RMS
    0.33 mm on the 64-design set), residual sd from the fit, floored at 0.5 mm. The exact gate still decides."""
    from sklearn.linear_model import LinearRegression
    from sklearn.preprocessing import PolynomialFeatures
    known = [(snap(r['u']), outer_radius_mm(r)) for r in rows if outer_radius_mm(r) is not None]
    X = np.array([k[0] for k in known]); R = np.array([k[1] for k in known])
    pf = PolynomialFeatures(2)
    lr = LinearRegression().fit(pf.fit_transform(X), R)
    sd = max(.5, float(np.std(lr.predict(pf.transform(X))-R)))
    return lambda Z: norm.cdf((SPACE.radius_limit_mm-lr.predict(pf.transform(np.atleast_2d(Z))))/sd)


def run(n_rounds):
    chosen = json.loads((OUT/'pipeline_check.json').read_text())['chosen_model']
    sn, kw = MODELS[chosen]
    assert sn, 'the BO loop works on snapped coordinates'
    for _ in range(n_rounds):
        k = len(rounds())
        rows = dataset()
        X, y, _ = xy(rows)
        t0 = time.time()
        # A6.5 (post hoc, after round 7 failed): when every checked candidate fails the exact gate, add those
        # gate results (exact outer radii) to the radius model and propose again; at most 5 refits.
        extra = []
        for attempt in range(6):
            pper, pgeo = periodic_classifier(rows), geometry_classifier(rows+extra)
            try:
                batch, rej = propose(X, y, Q, seed=k, kw=kw, accept=gate_accept, pvalid=lambda Z: pper(Z)*pgeo(Z),
                                     hard=lambda Z: pgeo(Z) >= .5)
                break
            except NoCandidate as e:
                if attempt == 5:
                    raise
                extra += [{'u': r['u'], 'feasible': False, 'gate_reason': r['reason']} for r in e.rejected]
        rej = extra+rej
        name = f'bo_v2_round_{k:02d}'
        designs = []
        for w, b in enumerate(batch):
            p = SPACE.decode(b['u'])
            spec = {'params': p, 'evaluator': EVALUATOR, 'settings': {}}
            designs.append({'id': 'd'+dist.digest(p)[:12], 'index': 1000+k*Q+w, 'worker': w, 'u': b['u'], 'params': p,
                            'input_hash': dist.digest(spec), 'proposal': b})
        m = {'name': name, 'schema': 1, 'evaluator': EVALUATOR, 'settings': {}, 'seed': k, 'workers': Q,
             'bounds_file': str(op.BOUNDS_FILE), 'designs': designs, 'model': chosen, 'gate_rejected': rej,
             'best_before': float(y.max()), 'n_data': int(len(y))}
        d = OUT/f'round_{k:02d}'; d.mkdir(parents=True, exist_ok=True)
        mf = d/'manifest.json'; mf.write_text(json.dumps(m, indent=1)+'\n')
        procs = []
        for w, dev in enumerate(DEVICES):
            env = dict(os.environ, QBLADE_DEVICE=str(dev))
            log = open(d/f'worker{w}.log', 'w')
            procs.append(subprocess.Popen([sys.executable, '-m', 'aero.distributed', 'run', '--manifest', str(mf),
                                           '--worker', str(w), '--label', f'main-pc-dev{dev}'], env=env,
                                          stdout=log, stderr=subprocess.STDOUT))
        codes = [p.wait() for p in procs]
        res = dist.merge(m, [dist.ROOT/'results'/name/f'main-pc-dev{dev}' for dev in DEVICES])
        (d/'merged.json').write_text(json.dumps(res, indent=1, default=str)+'\n')
        got = [(r['index'], r['valid'], r['objective'], r.get('ripple_dcq')) for r in res['rows']]
        print(json.dumps({'round': k, 'codes': codes, 'minutes': round((time.time()-t0)/60, 1), 'best_before': m['best_before'],
                          'results': got, 'predicted': [(b['predicted_mean'], b['predicted_sd']) for b in batch],
                          'gate_rejected': len(rej)}), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('check', 'run'))
    ap.add_argument('--rounds', type=int, default=1)
    a = ap.parse_args()
    check() if a.cmd == 'check' else run(a.rounds)


if __name__ == '__main__':
    main()
