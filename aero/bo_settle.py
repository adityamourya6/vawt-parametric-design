"""Ripple settling study and re-settle of promising designs (plans/SCREEN_AND_CONFIRM.md A17, A17b, A17c).

A17c (user: "list down 10 designs that are not settled from each blades and run them at 48 and 96 and look at what
they are settling"): per blade count, 10 valid designs whose ripple has not settled at 24 revolutions -- the A17
promising ones (top 3 by the ripple score 0.2 C + 0.8 Rn and top 3 by the balanced score 0.5 C + 0.5 Rn, merged),
filled to 10 at random (seed 17 + blade count) from the other unsettled designs -- plus 2 settled designs as controls
(random, same seed). Each is run once in QBlade v3 for 96 revolutions, same settings as the screen otherwise. No
QBlade setting depends on the run length, so the first 48 revolutions of that run are the 48-revolution run; the
full power history gives the ripple of every 3-revolution window, and the 5% settle rule (A4) is applied at
revolutions 24, 48, 72 and 96.

Use of the results (A17): only the ripple value and ripple-valid flag change, taken at the first of revolutions 48 / 96
where the ripple has settled, else at 96 (still unsettled). Cp stays the 24-revolution screen value.
`report` writes the ranking check (A17b: Spearman rho of 24- vs 48-revolution ripple per blade count; holds if >= 0.7
in every blade count), the settling summary, and a plot of ripple against revolutions.

  python -m aero.bo_settle select            # list the designs from the data so far
  python -m aero.bo_settle run [--wait]       # run them on both GPUs; --wait starts once the BO has stopped
  python -m aero.bo_settle report             # ranking check, settling summary, plot
"""
import argparse
import csv
import json
import queue
import random
import threading
import time
from pathlib import Path

import numpy as np

from aero import bo_blades as bo
from aero import optimisation as op
from aero import screen_evaluator as se

K = 3                           # A17: top K by each score
N_UNSETTLED = 10                # A17c: per blade count
N_CONTROL = 2                   # A17c: settled controls per blade count
SEED = 17
REVS = 96
CHECKS = (24, 48, 72, 96)
RHO_OK = .7                     # A17b: ranking holds if Spearman rho >= this in every blade count
DEVICES = (1, 2)
OUT = bo.RUN/'settle'
CASES = Path('output/screening/cases_v3_r96')


def _score(b, r, w):
    return w*(r['objective']-b.cr[0])/b.cr[1]+(1-w)*(b.rr[0]-r['ripple_dcq'])/b.rr[1]


def select(rows, k=K, n=N_UNSETTLED, n_control=N_CONTROL, seed=SEED):
    """{blade count: [(row, role)]}; role is 'promising', 'random' (unsettled) or 'control' (settled)."""
    picks = {}
    for nb in bo.BLADES:
        b = bo.Blade(nb, rows)
        ok = sorted((r for r in b.valid if r.get('ripple_dcq') is not None), key=lambda r: r['id'])
        hollow = [r for r in ok if not r.get('ripple_valid')]
        settled = [r for r in ok if r.get('ripple_valid')]
        chosen = {}
        for w in (bo.WEIGHTS['ripple'], bo.WEIGHTS['balanced']):
            for r in sorted(hollow, key=lambda r: -_score(b, r, w))[:k]:
                chosen[r['id']] = (r, 'promising')
        rng = random.Random(seed+nb)
        rest = [r for r in hollow if r['id'] not in chosen]
        for r in rng.sample(rest, max(0, min(n-len(chosen), len(rest)))):
            chosen[r['id']] = (r, 'random')
        for r in rng.sample(settled, min(n_control, len(settled))):
            chosen[r['id']] = (r, 'control')
        picks[nb] = list(chosen.values())
    return picks


def trajectory(folder, revs=3):
    """Ripple dCq of every `revs`-revolution window of a QBlade power history: [(end revolution, dCq, change)].
    Same definition as screen_evaluator.ripple (A2/A4), applied to every window instead of the last two."""
    case = json.loads((Path(folder)/'case.json').read_text())
    rows = list(csv.DictReader((Path(folder)/'history.csv').open()))
    p = np.array([float(r['power_W']) for r in rows])
    cp = p/(.5*case.get('rho_kg_m3', se.RHO)*case['area_m2']*case['speed_m_s']**3)
    n, tsr = case['steps_per_rev'], case['tsr']
    per = [(cp[i*n:(i+1)*n].max()-cp[i*n:(i+1)*n].min())/tsr for i in range(len(cp)//n)]
    out, prev = [], None
    for end in range(revs, len(per)+1, revs):
        d = float(np.mean(per[end-revs:end]))
        out.append((end, d, (d-prev)/prev if prev else None))
        prev = d
    return out


def summarise(points):
    """{revolution: {'ripple_dcq', 'settled', 'max_change'}} at CHECKS from per-TSR trajectories (mean over TSRs)."""
    res = {}
    for c in CHECKS:
        vals = [{e: (d, ch) for e, d, ch in tr}.get(c) for tr in points.values()]
        if vals and all(v is not None for v in vals):
            res[c] = {'ripple_dcq': float(np.mean([v[0] for v in vals])),
                      'settled': all(v[1] is not None and abs(v[1]) <= se.RIPPLE_TOL for v in vals),
                      'max_change': max((abs(v[1]) for v in vals if v[1] is not None), default=None)}
    return res


def run_one(r, device, role):
    f = OUT/f"{r['id']}.json"
    if f.exists():
        return json.loads(f.read_text())
    space = bo.space(int(r['params']['blade_count']))
    geometry, why = op.geometry_gate(space, r['params'], r['id'])
    if geometry is None:
        res = {'id': r['id'], 'role': role, 'error': why}
    else:
        t0 = time.time()
        work = CASES/r['id']
        ev = se.evaluate_v3(geometry, r['params'], workdir=work, revolutions=REVS, device=device)
        tr = {str(t): trajectory(work/f'tsr{t:.2f}') for t in se.OBJECTIVE_TSRS
              if (work/f'tsr{t:.2f}'/'history.csv').exists()}
        res = {'id': r['id'], 'role': role, 'blade_count': r['params']['blade_count'], 'cp_24': r['objective'],
               'ripple_dcq_24': r['ripple_dcq'], 'ripple_valid_24': bool(r.get('ripple_valid')),
               'valid_96': bool(ev.get('valid')), 'cp_96': ev.get('objective'), 'wall_min': (time.time()-t0)/60,
               'checks': summarise(tr) if len(tr) == len(se.OBJECTIVE_TSRS) else {}, 'trajectory': tr}
    OUT.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res, indent=1, default=str)+'\n')
    print(json.dumps({'id': r['id'], 'role': role, 'blades': res.get('blade_count'),
                      'wall_min': round(res.get('wall_min', 0), 1), 'error': res.get('error'),
                      **{f'settled_{k}': v['settled'] for k, v in res.get('checks', {}).items()}}), flush=True)
    return res


def run(wait=False):
    while wait and not (bo.RUN/'done.json').exists():
        time.sleep(300)
    rows, _ = bo.all_rows()
    sel = bo.RUN/'settle_selection.json'
    if sel.exists():                                # A17d: the list is frozen once written; restarts never redraw it
        byid = {r['id']: r for r in rows}
        picks = {int(nb): [(byid[d['id']], d['role']) for d in v] for nb, v in json.loads(sel.read_text()).items()}
    else:
        picks = select(rows)
        sel.write_text(json.dumps(
            {str(nb): [{'id': r['id'], 'role': role} for r, role in v] for nb, v in picks.items()}, indent=1)+'\n')
    q = queue.Queue()
    for nb in sorted(picks, reverse=True):          # slowest (4-blade) first, so both GPUs finish together
        for item in picks[nb]:
            q.put(item)

    def worker(dev):
        while True:
            try:
                r, role = q.get_nowait()
            except queue.Empty:
                return
            try:
                run_one(r, dev, role)
            except Exception as e:
                print(json.dumps({'id': r['id'], 'error': f'{type(e).__name__}: {e}'[:300]}), flush=True)
    th = [threading.Thread(target=worker, args=(d,)) for d in DEVICES]
    [t.start() for t in th]
    [t.join() for t in th]
    (bo.RUN/'settle_done.json').write_text(json.dumps({'designs': sum(len(v) for v in picks.values())})+'\n')
    print(json.dumps({'report': report()}), flush=True)


def _checks(s):
    return {int(k): v for k, v in (s.get('checks') or {}).items()}


def resettled(s):
    """(ripple_dcq, ripple_valid, revolution) from a study result by the A17 rule, or None if it cannot be used."""
    c = _checks(s)
    if not s.get('valid_96') or 96 not in c:
        return None
    for n in (48, 96):
        if c.get(n, {}).get('settled'):
            return c[n]['ripple_dcq'], True, n
    return c[96]['ripple_dcq'], False, 96


def apply(rows):
    """Rows with ripple fields replaced by the A17 rule where a study result exists (Cp unchanged)."""
    out = []
    for r in rows:
        f = OUT/f"{r['id']}.json"
        if f.exists():
            got = resettled(json.loads(f.read_text()))
            if got:
                r = dict(r, ripple_dcq=got[0], ripple_valid=got[1], resettled=got[2])
        out.append(r)
    return out


def spearman(a, b):
    from scipy.stats import spearmanr
    return float(spearmanr(a, b).correlation) if len(a) >= 3 else None


def report(plot=True):
    per = {}
    for f in sorted(OUT.glob('*.json')):
        s = json.loads(f.read_text())
        c = _checks(s)
        if s.get('valid_96') and 24 in c and 48 in c:
            per.setdefault(int(s['blade_count']), []).append(s)
    out = {}
    for nb, v in sorted(per.items()):
        c = lambda s, n: _checks(s).get(n, {})
        unsettled = [s for s in v if s['role'] != 'control']
        ratio = [c(s, 96)['ripple_dcq']/c(s, 24)['ripple_dcq'] for s in v if c(s, 96)]
        out[nb] = {'n': len(v), 'rho_24_48': spearman([c(s, 24)['ripple_dcq'] for s in v], [c(s, 48)['ripple_dcq'] for s in v]),
                   'median_ratio_96_to_24': float(np.median(ratio)) if ratio else None,
                   'replay_24_max_rel_diff': float(max(abs(c(s, 24)['ripple_dcq']-s['ripple_dcq_24'])/s['ripple_dcq_24'] for s in v)),
                   'unsettled_at_24': len(unsettled),
                   **{f'settled_at_{n}': sum(bool(c(s, n).get('settled')) for s in unsettled) for n in CHECKS[1:]},
                   'controls': sum(1 for s in v if s['role'] == 'control'),
                   'controls_settled_at_96': sum(bool(c(s, 96).get('settled')) for s in v if s['role'] == 'control')}
    rhos = [o['rho_24_48'] for o in out.values()]
    verdict = ('too few points' if not rhos or any(r is None for r in rhos) else
               'holds' if all(r >= RHO_OK for r in rhos) else 'does not hold')
    res = {'per_blades': out, 'rho_threshold': RHO_OK, 'ranking_verdict': verdict,
           'label': 'QBlade screen v3, unvalidated; settling of the simulated ripple only'}
    (bo.RUN/'settle_check.json').write_text(json.dumps(res, indent=1)+'\n')
    if plot and per:
        _plot(per)
    return res


def _plot(per):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, len(per), figsize=(5*len(per), 4))
    for ax, (nb, v) in zip(np.atleast_1d(axs), sorted(per.items())):
        for s in v:
            tr = list(s['trajectory'].values())
            ends = [e for e, _, _ in tr[0]]
            d = np.mean([[x for _, x, _ in t] for t in tr], axis=0)
            ctl = s['role'] == 'control'
            k = ends.index(12)                       # skip the start-up transient (first 9 revolutions)
            ax.plot(ends[k:], d[k:]/d[ends.index(24)], lw=1.2, ls=':' if ctl else '-', color='0.4' if ctl else None)
        ax.axhspan(.95, 1.05, color='0.92', zorder=0)
        for c in CHECKS:
            ax.axvline(c, color='0.85', lw=.8, zorder=0)
        ax.set_title(f'{nb} blades: {len(v)} designs (dotted = settled at 24)')
        ax.set_xlabel('revolutions (end of 3-revolution window)')
        ax.set_ylabel('ripple / ripple at 24 revolutions (grey band = 5%)')
    fig.suptitle('QBlade screen v3 ripple vs run length (unvalidated)')
    fig.tight_layout()
    fig.savefig(bo.RUN/'settle_trajectories.png', dpi=130)
    plt.close(fig)
    _plot_smoothed(per)


def smooth(y, k=5):
    """Centred moving average over k windows (k = 5: 15 revolutions); the window shrinks at the ends."""
    h = k//2
    return np.array([np.mean(y[max(0, i-h):i+h+1]) for i in range(len(y))])


def _plot_smoothed(per, k=5):
    """Same data as settle_trajectories.png: raw lines faint, a k-window moving average bold, median of the group black."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, len(per), figsize=(5.5*len(per), 4.4))
    for ax, (nb, v) in zip(np.atleast_1d(axs), sorted(per.items())):
        curves = []
        for j, s in enumerate(v):
            tr = list(s['trajectory'].values())
            ends = [e for e, _, _ in tr[0]]
            d = np.mean([[x for _, x, _ in t] for t in tr], axis=0)
            k0, ref = ends.index(12), d[ends.index(24)]
            x, y = np.array(ends[k0:]), d[k0:]/ref
            ctl = s['role'] == 'control'
            col = '0.35' if ctl else f'C{j % 10}'
            ax.plot(x, y, lw=.8, alpha=.25, color=col)
            ys = smooth(y, k)
            ax.plot(x, ys, lw=1.8, ls=':' if ctl else '-', color=col)
            curves.append(ys)
        ax.plot(x, np.median(curves, axis=0), color='k', lw=3, label='median of designs')
        ax.axhspan(.95, 1.05, color='0.92', zorder=0)
        for c in CHECKS:
            ax.axvline(c, color='0.85', lw=.8, zorder=0)
        ax.set_title(f'{nb} blades: {len(v)} designs (dotted = settled at 24)')
        ax.set_xlabel('revolutions')
        ax.set_ylabel('ripple / ripple at 24 revolutions')
        ax.legend(loc='upper left', fontsize=8, frameon=False)
    fig.suptitle(f'QBlade screen v3 ripple vs run length, {3*k}-revolution moving average (faint: raw 3-revolution windows; '
                 'grey band: ±5%; unvalidated)', fontsize=10)
    fig.tight_layout()
    fig.savefig(bo.RUN/'settle_trajectories_smoothed.png', dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('select', 'run', 'report'))
    ap.add_argument('--wait', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'select':
        rows, _ = bo.all_rows()
        for nb, v in select(rows).items():
            print(nb, [(r['id'], role, round(r['ripple_dcq'], 3)) for r, role in v])
    elif a.cmd == 'report':
        print(json.dumps(report(), indent=1))
    else:
        run(a.wait)


if __name__ == '__main__':
    main()
