"""3-PC multi-objective Bayesian optimisation, one search per blade count (plans/SCREEN_AND_CONFIRM.md A9-A11).

Design (fixed in the plan before the run):
- Initial data: a scrambled 5-D Sobol set of 50 designs per blade count N = 2, 3, 4 (seeds 0, 1, 2), evaluator
  qblade-screen-v3 (QBlade with support arms).
- Three searches per blade count, one per weighting of the normalised objectives
    C  = (Cp - Cp_min) / (Cp_max - Cp_min),   Rn = (rip_max - rip) / (rip_max - rip_min)   (ranges: valid data of N)
    power: C          balanced: 0.5 C + 0.5 Rn          ripple: 0.2 C + 0.8 Rn
- Each round: every active search proposes one design (EI on its weighted score x P(periodic) x P(radius), a hard
  radius filter, the exact geometry gate, kriging believer between the round's proposals). Slots of stopped searches
  go round-robin to active ones, so a round has 9 proposals while any search is active.
- A search stops when its best score (in Cp-equivalent units: score x Cp range) has not improved by more than
  0.005 over the last 5 rounds AND its proposal's EI (same units) is below 0.005; or after 30 rounds.
Execution (user decision 2026-11-23: one PC; the other PCs run Ansys): this PC runs the whole dataset with one
QBlade worker per OpenCL device (default devices 1 = AMD iGPU and 2 = RTX). Each round is a manifest; the workers run
their share with aero.distributed.run_slice in parallel; then the next round is proposed. Resumable at any point.

  python -m aero.bo_blades init [--n 50] [--devices 1 2]
  python -m aero.bo_blades run [--devices 1 2]          # until every search has stopped
  python -m aero.bo_blades status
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

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT/'distributed'/'bo_v3'
BLADES = (2, 3, 4)
WEIGHTS = {'power': 1.0, 'balanced': .5, 'ripple': .2}
THRESH, PATIENCE, CAP = .005, 5, 30
SETTLE_GATE = False             # A18: True restores the A9/A10b rule (observed best from ripple-valid designs only)
MIN_DIST, N_CAND = .05, 4096
GATE = op.geometry_gate          # exact geometry gate; tests replace it with a fast stand-in


def space(n):
    return op.Space(blade_counts=[n])


# --- files ---------------------------------------------------------------------------------------------------------

def manifests():
    return sorted((RUN/'manifests').glob('round_*.json'))


def config():
    return json.loads((RUN/'config.json').read_text())


def results_dir(m):
    return RUN/'results'/m['name']


def load_rows(m):
    dirs = [p for p in results_dir(m).glob('*') if p.is_dir()]
    res = dist.merge(m, dirs) if dirs else {'rows': [], 'missing': [d['id'] for d in m['designs']]}
    return res['rows'], res['missing']


def all_rows():
    rows, complete = [], True
    for f in manifests():
        m = json.loads(f.read_text())
        r, missing = load_rows(m)
        rows += [dict(x, round=m['round']) for x in r]
        complete = complete and not missing
    return rows, complete


def design_entry(params, index, worker, evaluator, extra=None):
    spec = {'params': params, 'evaluator': evaluator, 'settings': {}}
    d = {'id': 'd'+dist.digest(params)[:12], 'index': index, 'worker': worker, 'params': params,
         'u': [float(x) for x in space(params['blade_count']).encode(params)], 'input_hash': dist.digest(spec)}
    if extra:
        d.update(extra)
    return d


def write_manifest(rnd, designs, cfg, note):
    m = {'name': f"{cfg['name']}_round_{rnd:03d}", 'schema': 1, 'round': rnd, 'evaluator': cfg['evaluator'],
         'settings': {}, 'workers': cfg['workers'], 'bounds_file': str(op.BOUNDS_FILE), 'designs': designs, 'note': note}
    (RUN/'manifests').mkdir(parents=True, exist_ok=True)
    (RUN/'manifests'/f'round_{rnd:03d}.json').write_text(json.dumps(m, indent=1)+'\n')
    return m


# --- init ------------------------------------------------------------------------------------------------------------

def init(workers=2, n=50, evaluator='qblade-screen-v3', name='bo_v3'):
    if manifests():
        raise SystemExit('already initialised: ' + str(RUN))
    cfg = {'name': name, 'workers': workers, 'evaluator': evaluator, 'n_per_blade': n, 'blades': list(BLADES),
           'weights': WEIGHTS, 'threshold_cp': THRESH, 'patience': PATIENCE, 'cap_rounds': CAP,
           'rule': 'plans/SCREEN_AND_CONFIRM.md A9-A11'}
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/'config.json').write_text(json.dumps(cfg, indent=1)+'\n')
    designs, i = [], 0
    for seed, nb in enumerate(BLADES):
        sp = space(nb)
        m = int(2**math.ceil(math.log2(n)))
        for u in qmc.Sobol(sp.dim, scramble=True, seed=seed).random(m)[:n]:
            designs.append(design_entry(sp.decode(u), i, i % workers, evaluator, {'source': f'sobol N={nb}'}))
            i += 1
    write_manifest(0, designs, cfg, f'initial Sobol set, {n} per blade count')
    (RUN/'state.json').write_text(json.dumps({'round': 0, 'searches': {}}, indent=1)+'\n')
    return len(designs)


# --- surrogates and proposals ---------------------------------------------------------------------------------------

def gp(X, y):
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
    k = ConstantKernel(1.)*Matern(np.full(X.shape[1], .3), (1e-2, 10.), nu=1.5)+WhiteKernel(1e-4, (1e-8, 1e-1))
    return GaussianProcessRegressor(k, normalize_y=True, n_restarts_optimizer=4, random_state=0).fit(X, y)


def radius_mm(r):
    if r.get('feasible'):
        v = (r.get('details') or {}).get('r_ref_m')
        return 1000*v if v else None
    import re
    m = re.search(r'outer_radius ([\d.]+)', r.get('gate_reason') or '')
    return float(m.group(1)) if m else None


class Blade:
    """Data and models of one blade count."""

    def __init__(self, nb, rows):
        self.nb, self.sp = nb, space(nb)
        mine = [r for r in rows if int(r['params']['blade_count']) == nb]
        self.all = mine
        self.valid = [r for r in mine if r['feasible'] and r['valid']]
        self.rv = [r for r in self.valid if r.get('ripple_valid')]
        self.Xv = np.array([self.sp.encode(r['params']) for r in self.valid])
        self.cp = np.array([r['objective'] for r in self.valid])
        # A10b: the ripple surrogate learns from every valid design's ripple value (converged or not); picks and the
        # observed best still use ripple-valid designs only (A9).
        rwv = [r for r in self.valid if r.get('ripple_dcq') is not None and math.isfinite(r['ripple_dcq'])]
        self.Xr = np.array([self.sp.encode(r['params']) for r in rwv]) if rwv else np.zeros((0, 5))
        self.rip = np.array([r['ripple_dcq'] for r in rwv])
        rips = np.array([r['ripple_dcq'] for r in self.valid if r.get('ripple_dcq') is not None])
        self.cr = (self.cp.min(), max(np.ptp(self.cp), 1e-9)) if len(self.cp) else (0., 1.)
        self.rr = (rips.max(), max(np.ptp(rips), 1e-9)) if len(rips) else (0., 1.)

    def ready(self, w):
        return len(self.valid) >= 8 and (w == 1 or len(self.rip) >= 8)

    def score_obs(self, w, upto=None):
        """Best observed weighted score (ripple-valid designs unless w = 1), optionally using data up to a round."""
        # A18 (user, 2026-11-25): the settle flag no longer gates anything; every valid design counts.
        pool = self.valid if (w == 1 or not SETTLE_GATE or len(self.rv) < 3) else self.rv
        pool = [r for r in pool if upto is None or r['round'] <= upto]
        if not pool:
            return -np.inf
        return max(w*(r['objective']-self.cr[0])/self.cr[1]+(1-w)*(self.rr[0]-r['ripple_dcq'])/self.rr[1] for r in pool)

    def feasibility(self):
        feas = [r for r in self.all if r['feasible']]
        X = np.array([self.sp.encode(r['params']) for r in feas])
        ok = np.array([bool(r['valid']) for r in feas])
        pper = op._feasibility(X, ok) if len(feas) else (lambda Z: np.ones(len(Z)))
        from sklearn.linear_model import LinearRegression
        from sklearn.preprocessing import PolynomialFeatures
        known = [(self.sp.encode(r['params']), radius_mm(r)) for r in self.all if radius_mm(r) is not None]
        Xr = np.array([k[0] for k in known]); R = np.array([k[1] for k in known])
        pf = PolynomialFeatures(2); lr = LinearRegression().fit(pf.fit_transform(Xr), R)
        sd = max(.5, float(np.std(lr.predict(pf.transform(Xr))-R)))
        lim = self.sp.radius_limit_mm
        pgeo = lambda Z: norm.cdf((lim-lr.predict(pf.transform(np.atleast_2d(Z))))/sd)
        return pper, pgeo


def ei(mu, sd, best, xi=.0):
    sd = np.maximum(sd, 1e-12)
    z = (mu-best-xi)/sd
    return (mu-best-xi)*norm.cdf(z)+sd*norm.pdf(z)


def propose_round(rows, state, cfg, rnd, gate=None):
    """One round of proposals for all active searches. Updates state; returns (designs, report)."""
    gate = gate or GATE
    blades = {nb: Blade(nb, rows) for nb in BLADES}
    active, report = [], {}
    for nb, b in blades.items():
        for wname, w in WEIGHTS.items():
            key = f'N{nb}_{wname}'
            s = state['searches'].setdefault(key, {'status': 'active', 'rounds': 0})
            if s['status'] != 'active':
                continue
            if not b.ready(w):
                s['note'] = f'waiting: {len(b.valid)} valid, {len(b.rip)} with ripple'
                continue
            s['ripple_valid_designs'] = len(b.rv)
            # best-so-far history in Cp-equivalent units, current normalisation
            hist = [b.score_obs(w, upto=r)*b.cr[1] for r in range(rnd)]
            s['best_cp_equiv'] = hist[-1] if hist else None
            stalled = (len(hist) > PATIENCE and hist[-1]-hist[-1-PATIENCE] <= THRESH
                       and s['rounds']-s.get('reopened_at', 0) >= PATIENCE)     # A18: >= PATIENCE rounds after a reopen
            s['stalled'] = bool(stalled)
            if s['rounds'] >= CAP:
                s['status'], s['stop_reason'] = 'stopped', f'cap {CAP} rounds'
                continue
            active.append((key, nb, w))
    if not active:
        return [], {'note': 'no active search'}
    # allocate 9 slots round-robin over active searches
    slots = [active[i % len(active)] for i in range(len(BLADES)*len(WEIGHTS))]
    designs, fant = [], {}
    for idx, (key, nb, w) in enumerate(slots):
        b = blades[nb]
        Xv, cp = b.Xv, b.cp
        Xr, rip = b.Xr, b.rip
        if nb in fant:
            Xv = np.vstack([Xv, fant[nb]['X']]); cp = np.append(cp, fant[nb]['cp'])
            Xr = np.vstack([Xr, fant[nb]['X']]); rip = np.append(rip, fant[nb]['rip'])
        gc = gp(Xv, cp)
        gr = gp(Xr, rip) if w < 1 else None
        pper, pgeo = b.feasibility()
        rng = np.random.default_rng(1000*rnd+idx)
        cand = qmc.Sobol(5, scramble=True, seed=1000*rnd+idx).random(N_CAND)
        top = Xv[np.argsort(-cp)[:8]]
        cand = np.vstack([cand, np.clip(top[:, None, :]+rng.normal(0, .05, (len(top), 64, 5)), 0, 1).reshape(-1, 5)])
        cand = cand[pgeo(cand) >= .5]
        mc, sc = gc.predict(cand, return_std=True)
        mr, sr = gr.predict(cand, return_std=True) if gr is not None else (np.zeros(len(cand)), np.zeros(len(cand)))
        mu = w*(mc-b.cr[0])/b.cr[1]+(1-w)*(b.rr[0]-mr)/b.rr[1]
        sd = np.sqrt((w*sc/b.cr[1])**2+((1-w)*sr/b.rr[1])**2)
        best = b.score_obs(w)
        a = ei(mu, sd, best)*pper(cand)*pgeo(cand)
        taken = np.vstack([b.sp.encode(r['params']) for r in b.all]+([fant[nb]['X']] if nb in fant else []))
        pick, checks, rejected = None, 0, []
        for i in np.argsort(-a):
            if np.min(np.linalg.norm(taken-cand[i], axis=1)) < MIN_DIST:
                continue
            if checks == 60:
                break
            checks += 1
            p = b.sp.decode(cand[i])
            g, why = gate(b.sp, p, 'bo_gate_check')
            if g is not None:
                pick = (i, p)
                break
            rejected.append(why)
        if pick is None:
            report[f'slot{idx}_{key}'] = {'error': 'no acceptable candidate', 'rejected': len(rejected)}
            continue
        i, p = pick
        ei_cp = float(ei(mu[i:i+1], sd[i:i+1], best)[0])*b.cr[1]
        s = state['searches'][key]
        if s.get('stalled') and ei_cp < THRESH and slots.index((key, nb, w)) == idx:
            s['status'], s['stop_reason'] = 'stopped', (f'converged: best gain <= {THRESH} over {PATIENCE} rounds '
                                                        f'and EI {ei_cp:.4g} < {THRESH}')
            continue
        f = fant.setdefault(nb, {'X': np.zeros((0, 5)), 'cp': np.zeros(0), 'rip': np.zeros(0)})
        if gr is None:                                       # power slot: fantasise ripple from the ripple model
            gr0 = gp(Xr, rip)
            mr[i] = gr0.predict(cand[i:i+1])[0]
        f['X'] = np.vstack([f['X'], cand[i]]); f['cp'] = np.append(f['cp'], mc[i]); f['rip'] = np.append(f['rip'], mr[i])
        designs.append(design_entry(p, 100000+1000*rnd+idx, len(designs) % cfg['workers'], cfg['evaluator'],
                                    {'search': key, 'weight': w, 'predicted_cp': float(mc[i]),
                                     'predicted_ripple': float(mr[i]), 'ei_cp_equiv': ei_cp, 'gate_rejected': len(rejected)}))
        if slots.index((key, nb, w)) == idx:
            s['rounds'] += 1
        s.pop('note', None)
    return designs, report


# --- single-PC runner ----------------------------------------------------------------------------------------------

def step():
    """Propose the next round if the current one is complete. Returns 'proposed', 'done' or 'incomplete'."""
    if (RUN/'done.json').exists():
        return 'done'
    rows, complete = all_rows()
    if not complete:
        return 'incomplete'
    cfg = config()
    state = json.loads((RUN/'state.json').read_text())
    rnd = len(manifests())
    designs, report = propose_round(rows, state, cfg, rnd)
    state['round'] = rnd
    if not designs:
        for v in state['searches'].values():
            if v['status'] == 'active':
                v['status'], v['stop_reason'] = 'not run', v.get('note', 'never ready')
        (RUN/'state.json').write_text(json.dumps(state, indent=1)+'\n')
        (RUN/'done.json').write_text(json.dumps({'finished_after_round': rnd-1, 'searches': state['searches'],
                                                 'report': report}, indent=1)+'\n')
        return 'done'
    write_manifest(rnd, designs, cfg, 'BO proposals')
    (RUN/'state.json').write_text(json.dumps(state, indent=1)+'\n')
    with (RUN/'rounds.log').open('a') as f:
        f.write(json.dumps({'round': rnd, 'designs': len(designs), 'report': report,
                            'searches': {k: v['status'] for k, v in state['searches'].items()}})+'\n')
    return 'proposed'


def work(label, k, evaluator=None):
    """Run every unfinished design assigned to worker k in every manifest (one pass)."""
    env = dist.environment(label)
    n = 0
    for f in manifests():
        m = json.loads(f.read_text())
        n += dist.run_slice(m, k, results_dir(m)/label, env, evaluator=evaluator, gate=GATE)
    return n


def run(devices=(1, 2)):
    """One worker process per OpenCL device, all on this PC; rounds until every search has stopped."""
    lock = json.loads(dist.LOCK.read_text()) if dist.LOCK.exists() else None
    problems = dist.check_environment(dist.environment('main-pc'), lock) if lock else ['no lock file']
    if problems:
        raise SystemExit(f'environment check failed (commit aero/ first): {problems}')
    if config()['workers'] != len(devices):
        raise SystemExit('device count differs from the workers the manifests were written for')
    retries = 0
    while True:
        procs = []
        for k, dev in enumerate(devices):
            env = dict(os.environ, QBLADE_DEVICE=str(dev))
            log = (RUN/f'worker_dev{dev}.log').open('a')
            procs.append(subprocess.Popen([sys.executable, '-m', 'aero.bo_blades', 'work', '--label', f'main-pc-dev{dev}',
                                           '--worker', str(k)], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT))
        codes = [p.wait() for p in procs]
        if any(codes):
            raise SystemExit(f'worker failed: exit codes {codes}')
        res = step()
        print(time.strftime('%H:%M'), res, len(manifests()), 'rounds', flush=True)
        if res == 'done':
            return
        if res == 'incomplete':                     # e.g. designs added to a manifest during a pass: run them
            retries += 1
            if retries > 3:
                raise SystemExit('round still incomplete after 3 extra worker passes: see worker logs')
        else:
            retries = 0


def reopen(key, why):
    """A18: set a stopped search active again; it then runs at least PATIENCE rounds before it can converge."""
    f = RUN/'state.json'
    state = json.loads(f.read_text())
    s = state['searches'][key]
    s.update(status='active', reopened_at=s['rounds'], reopen_reason=why, previous_stop=s.pop('stop_reason', None))
    f.write_text(json.dumps(state, indent=1)+'\n')
    return s


def status():
    rows, complete = all_rows()
    st = json.loads((RUN/'state.json').read_text()) if (RUN/'state.json').exists() else {}
    for nb in BLADES:
        b = Blade(nb, rows)
        print(f'N={nb}: {len(b.all)} evaluated, {len(b.valid)} valid, {len(b.rv)} ripple-valid, '
              f'best Cp {b.cp.max() if len(b.cp) else float("nan"):.4f}')
    print('rounds written:', len(manifests()), '| current round complete:', complete)
    for k, v in st.get('searches', {}).items():
        print(f"  {k:14s} {v['status']:8s} rounds {v['rounds']:2d} {v.get('stop_reason', v.get('note', ''))}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('init', 'run', 'work', 'status', 'reopen'))
    ap.add_argument('--search'); ap.add_argument('--why', default='')
    ap.add_argument('--n', type=int, default=50); ap.add_argument('--devices', type=int, nargs='+', default=[1, 2])
    ap.add_argument('--evaluator', default='qblade-screen-v3'); ap.add_argument('--label'); ap.add_argument('--worker', type=int)
    a = ap.parse_args()
    if a.cmd == 'init':
        print(init(len(a.devices), a.n, a.evaluator), 'initial designs')
    elif a.cmd == 'run':
        run(tuple(a.devices))
    elif a.cmd == 'work':
        print(work(a.label, a.worker), 'designs evaluated', flush=True)
    elif a.cmd == 'reopen':
        print(reopen(a.search, a.why))
    else:
        status()


if __name__ == '__main__':
    main()
