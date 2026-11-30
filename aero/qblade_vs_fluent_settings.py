"""EXPLORATORY (post hoc, not preregistered): which QBlade settings come closest to the Fluent GPU results for
baseline, C02 and C08 at TSR 1.25 and 1.5. Fluent misses the measured Cheng rotor by 0.22 (fluent3d/RESULTS_GPU_CAMPAIGN.md),
so agreement with Fluent is NOT accuracy; nothing here changes the screen settings.

Same 3D set-up as the screen (aero/screen_evaluator.py: unwrapped stations, Sheldahl NACA 0015, LLFVW, 24 revs,
20 panels), one setting changed at a time.
Usage: python -m aero.qblade_vs_fluent_settings [device]
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

from aero import rvat_qblade as rq
from aero import screen_evaluator as se

SRC = Path('output/aero_foundation/20261109/accepted_sections')
FL = Path('output/rotor_validation/20261121/fluent3d')
OUT = Path('output/rotor_validation/20261123/qblade_vs_fluent')
DESIGNS = ('doe1105base', 'doe1105c02', 'doe1105c08')
TSRS = (1.25, 1.5)
SCREEN = {'dynstall': 'oye', 'two_point': False, 'dphi_deg': 5., 'tf_oye': 8}
CONFIGS = {'screen (2-pt off, OYE 8, 5 deg)': {},
           '2-point correction on': {'two_point': True},
           'OYE time constant 4': {'tf_oye': 4},
           'OYE time constant 12': {'tf_oye': 12},
           'dynamic stall off': {'dynstall': 'none'},
           'time step 2.5 deg': {'dphi_deg': 2.5},
           '2-pt on + 2.5 deg': {'two_point': True, 'dphi_deg': 2.5}}


def fluent(d, t):
    s = json.loads((FL/'runs'/f'{d}_tsr{t:g}_gpu'/'status.json').read_text())
    return s['cp_last3'], s['ripple_dcq_per_rev'][-1]


def point(d, t, name, cfg, device):
    c = {**SCREEN, **cfg}
    if not cfg:                                   # the screen setting already ran for the Fluent comparison
        f = FL/'qblade_v2'/'cases'/d/f'tsr{t:.2f}'
    else:
        f = OUT/'cases'/f"{d}_tsr{t:.2f}_{c['dynstall']}_tp{int(c['two_point'])}_oye{c['tf_oye']}_d{c['dphi_deg']:g}"
        if not (f/'history.csv').exists():
            acc = json.loads((SRC/f'{d}.json').read_text())
            f.mkdir(parents=True, exist_ok=True)
            src = f/'sections.json'
            src.write_text(json.dumps(acc))
            se.build_polar()
            rq.write_case(f, t, speed=se.WIND, dynstall=c['dynstall'], dphi_deg=c['dphi_deg'], revolutions=24,
                          panels=20, stations=se.stations(src), blades=int(acc['blade_count']), polar=se.POLAR,
                          airfoil=se.FOIL, rho=se.RHO, nu=se.NU, radius_ref=float(acc['reference_geometry']['radius_m']),
                          two_point=c['two_point'], tf_oye=c['tf_oye'])
            info = rq.run_case(f, timeout=4*3600, device=device)
            print(json.dumps({'case': f.name, 'wall_min': round(info['wall_s']/60, 1)}), flush=True)
            (f/'results.txt').unlink(missing_ok=True)
            for sub in ('Polars', 'Airfoils'):
                shutil.rmtree(f/sub, ignore_errors=True)
    m = rq.window_means(f)
    r = se.ripple(f, t)
    return {'cp': m['cp_last3'], 'periodic': abs(m['cp_change']) <= .01, 'ripple': r['ripple_dcq'],
            'ripple_converged': r['ripple_converged']}


def kendall(a, b):
    n, s = len(a), 0
    for i in range(n):
        for j in range(i+1, n):
            s += np.sign(a[i]-a[j])*np.sign(b[i]-b[j])
    return s/(n*(n-1)/2)


def main(device=None):
    OUT.mkdir(parents=True, exist_ok=True)
    fl = {(d, t): fluent(d, t) for d in DESIGNS for t in TSRS}
    rep = {'label': 'EXPLORATORY, post hoc; Fluent is not validated (misses Cheng by 0.22); agreement with Fluent is not accuracy',
           'fluent': {f'{d} {t}': {'cp': v[0], 'ripple': v[1]} for (d, t), v in fl.items()}, 'configs': {}}
    import queue, threading
    q = queue.Queue()
    for name, cfg in CONFIGS.items():
        if cfg:
            for d in DESIGNS:
                for t in TSRS:
                    q.put((d, t, name, cfg))

    def work(dev):                       # run every case first, two at a time (one per OpenCL device)
        while True:
            try:
                d, t, name, cfg = q.get_nowait()
            except queue.Empty:
                return
            try:
                point(d, t, name, cfg, dev)
            except Exception as e:
                print(json.dumps({'failed': f'{d} {t} {name}', 'error': str(e)[:200]}), flush=True)
    th = [threading.Thread(target=work, args=(dv,)) for dv in ((1, 2) if device is None else (device,))]
    [x.start() for x in th]
    [x.join() for x in th]
    for name, cfg in CONFIGS.items():
        pts = {(d, t): point(d, t, name, cfg, device) for d in DESIGNS for t in TSRS}
        e = [pts[k]['cp']-fl[k][0] for k in pts]
        er = [pts[k]['ripple']-fl[k][1] for k in pts]
        rep['configs'][name] = {
            'cp_mae_vs_fluent': float(np.mean(np.abs(e))), 'cp_rms_vs_fluent': float(np.sqrt(np.mean(np.square(e)))), 'cp_mean_bias': float(np.mean(e)),
            'cp_max_abs': float(np.max(np.abs(e))),
            'ripple_mae_vs_fluent': float(np.mean(np.abs(er))), 'ripple_rms_vs_fluent': float(np.sqrt(np.mean(np.square(er)))),
            'kendall_cp_per_tsr': {str(t): kendall([pts[(d, t)]['cp'] for d in DESIGNS], [fl[(d, t)][0] for d in DESIGNS]) for t in TSRS},
            'kendall_ripple_per_tsr': {str(t): kendall([pts[(d, t)]['ripple'] for d in DESIGNS], [fl[(d, t)][1] for d in DESIGNS]) for t in TSRS},
            'all_periodic': all(p['periodic'] for p in pts.values()),
            'points': {f'{d} {t}': pts[(d, t)] for d, t in pts}}
        (OUT/'results.json').write_text(json.dumps(rep, indent=1)+'\n')
        c = rep['configs'][name]
        print(json.dumps({name: {k: c[k] for k in ('cp_rms_vs_fluent', 'cp_mean_bias', 'ripple_rms_vs_fluent', 'all_periodic')}}), flush=True)
    # SELECTION_RULE.md amendment 1: score = MAE_Cp/MAE_Cp(screen) + MAE_ripple/MAE_ripple(screen); lowest eligible wins
    cs = rep['configs']
    s0 = cs['screen (2-pt off, OYE 8, 5 deg)']
    for c in cs.values():
        c['score'] = c['cp_mae_vs_fluent']/s0['cp_mae_vs_fluent'] + c['ripple_mae_vs_fluent']/s0['ripple_mae_vs_fluent']
        c['fluent_cp_ranking_both_tsr'] = all(v == 1 for v in c['kendall_cp_per_tsr'].values())
    elig = sorted([n for n, c in cs.items() if c['all_periodic']], key=lambda n: cs[n]['score'])
    if elig:
        best = elig[0]
        tied = [n for n in elig if cs[n]['score']-cs[best]['score'] <= .05]
        if len(tied) > 1:                       # tie: Fluent ranking at both TSRs, then fewer changes from the screen
            tied.sort(key=lambda n: (not cs[n]['fluent_cp_ranking_both_tsr'], len(CONFIGS[n]), cs[n]['score']))
            best = tied[0]
        rep['selection'] = {'winner': best, 'tied_within_0.05': tied, 'ranking_by_score': elig}
    else:
        rep['selection'] = {'winner': None, 'reason': 'no configuration periodic at all 6 points'}
    (OUT/'results.json').write_text(json.dumps(rep, indent=1)+'\n')
    print(json.dumps(rep['selection'], indent=1), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
