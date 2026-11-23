"""QBlade constant calibration on the Cheng et al. helical rotor, with held-out tip speed ratios.

Preregistration: output/rotor_validation/20261123/qblade_calibration/PREREGISTRATION.md (fixed before any run).
Same rotor, polar (route S, Sheldahl NACA 0018) and inflow as aero/cheng_benchmark.py; only the time step and the
named model constants change. Every case is cached by its folder name, so the campaign can be stopped and resumed.
Cases inside one phase run two at a time, one per OpenCL device (1 = AMD iGPU, 2 = RTX 3060).
Usage: python -m aero.qblade_calibration [wait] [smoke]
"""
import json
import queue
import shutil
import sys
import threading
import time
from itertools import product
from pathlib import Path

import numpy as np

from aero import rvat_qblade as rq
from aero import cheng_benchmark as cb

OUT = Path('output/rotor_validation/20261123/qblade_calibration')
POLAR = cb.OUTPUT/'polars'/'naca0018_S.plr'
FOIL = cb.OUTPUT/'polars'/'foil.afl'
MEAS = {round(p['tsr'], 3): p['cp'] for p in cb.REF['measured']}
FIT, HELD = (0.9, 1.251, 1.801), (1.14, 1.46, 2.3)
BASE = {'tf_oye': 8, 'vortex_viscosity': 800, 'wake_core': 0.05, 'bound_core': 1.0, 'two_point': True}
SCAN = {'tf_oye': (2, 4, 6, 12), 'vortex_viscosity': (100, 400, 2000), 'wake_core': (0.02, 0.1, 0.2),
        'bound_core': (0.5,), 'two_point': (False,)}
LEVELS = {k: (BASE[k],)+v for k, v in SCAN.items()}
REVS, COARSE, FINE, N_CONFIRM = 24, 5., 2.5, 3
DEVICES = (1, 2)
FLUENT_LOCK = Path('output/rotor_validation/20261121/fluent3d/geometry/sign_check.done')
REPRO = {0.9: .0315, 1.251: .0916, 1.801: -.1238}       # earlier route-S values at 5 deg (cheng_helical/results.json)


def tag(cfg, dphi, revs=REVS):
    c = {**BASE, **cfg}
    return (f"d{dphi:g}_r{revs}_oye{c['tf_oye']:g}_vv{c['vortex_viscosity']:g}_wc{c['wake_core']:g}"
            f"_bc{c['bound_core']:g}_tp{int(c['two_point'])}")


def folder_of(cfg, tsr, dphi, revs=REVS):
    return OUT/'cases'/f'{tag(cfg, dphi, revs)}_tsr{tsr:.3f}'


def run(cfg, tsr, dphi, revs=REVS, device=None):
    folder = folder_of(cfg, tsr, dphi, revs)
    res = folder/'result.json'
    if res.exists():
        return json.loads(res.read_text())
    c = {**BASE, **cfg}
    rq.write_case(folder, tsr, speed=cb.SPEED, dynstall='oye', dphi_deg=dphi, revolutions=revs, panels=20,
                  stations=cb.stations(), blades=cb.BLADES, polar=POLAR, airfoil=FOIL, rho=cb.RHO, nu=cb.NU,
                  radius_ref=cb.RADIUS, **c)
    info = rq.run_case(folder, timeout=6*3600, device=device)
    try:
        m = rq.window_means(folder)
        m.update(periodic=abs(m['cp_change']) <= .01, ok=True)
    except Exception as e:
        m = {'ok': False, 'error': f'{type(e).__name__}: {e}'[:300], 'periodic': False, 'cp_last3': None}
    m.update(info, device=device, tsr=tsr, dphi=dphi, revs=revs, **c, measured=MEAS[round(tsr, 3)])
    (folder/'results.txt').unlink(missing_ok=True)
    for sub in ('Polars', 'Airfoils'):
        shutil.rmtree(folder/sub, ignore_errors=True)
    res.write_text(json.dumps(m, indent=1)+'\n')
    print(json.dumps({'case': folder.name, 'device': device, 'cp': m.get('cp_last3'), 'periodic': m['periodic'],
                      'wall_min': round(info['wall_s']/60, 1)}), flush=True)
    return m


def run_all(tasks):
    """Run (cfg, tsr, dphi) tasks two at a time, one worker per device. Returns results in task order."""
    q, out = queue.Queue(), {}
    for i, t in enumerate(tasks):
        q.put((i, t))

    def worker(dev):
        while True:
            try:
                i, (cfg, tsr, dphi) = q.get_nowait()
            except queue.Empty:
                return
            try:
                out[i] = run(cfg, tsr, dphi, device=dev)
            except Exception as e:
                out[i] = {'ok': False, 'periodic': False, 'cp_last3': None, 'error': f'{type(e).__name__}: {e}'[:300]}
    th = [threading.Thread(target=worker, args=(d,)) for d in DEVICES]
    [t.start() for t in th]
    [t.join() for t in th]
    return [out[i] for i in range(len(tasks))]


def score(cfg, tsrs, dphi):
    rs = [run(cfg, t, dphi) for t in tsrs]          # already computed by run_all: cached reads
    if not all(r['ok'] and r['periodic'] for r in rs):
        return None
    return float(np.sqrt(np.mean([(r['cp_last3']-r['measured'])**2 for r in rs])))


def main(wait=False, smoke=False):
    OUT.mkdir(parents=True, exist_ok=True)
    if smoke:
        print(json.dumps(run({}, 1.251, 2., 6), indent=1))
        return
    if wait:
        while not FLUENT_LOCK.exists():
            time.sleep(60)
    t0 = time.time()
    rep = {'started': time.strftime('%Y-%m-%d %H:%M:%S'), 'preregistration': 'PREREGISTRATION.md'}
    save = lambda: (OUT/'results.json').write_text(json.dumps(rep, indent=1, default=str)+'\n')
    # B. one-factor scans at the coarse step (includes the baseline = step A's reproduction check)
    cfgs = [{}] + [{k: v} for k in SCAN for v in SCAN[k]]
    run_all([(c, t, COARSE) for c in cfgs for t in FIT])
    base = {t: run({}, t, COARSE) for t in FIT}
    rep['A_reproduction_5deg'] = {f'{t:.3f}': {'now': base[t]['cp_last3'], 'earlier': REPRO[t],
                                               'within_0.005': base[t]['ok'] and abs(base[t]['cp_last3']-REPRO[t]) <= .005}
                                  for t in FIT}
    base_rms = score({}, FIT, COARSE)
    scans = {k: {str(v): score({k: v}, FIT, COARSE) for v in SCAN[k]} | {str(BASE[k]): base_rms} for k in SCAN}
    rep['B_scans_fit_rms_5deg'] = {'baseline': base_rms, **scans}
    save()
    # C. two-factor grid on the two most influential constants
    big = 1e9
    influence = {k: (base_rms if base_rms is not None else big)-min([x for x in s.values() if x is not None] or [big])
                 for k, s in scans.items()}
    top = sorted(influence, key=influence.get, reverse=True)[:2]
    keep = {k: sorted([v for v in LEVELS[k] if scans[k][str(v)] is not None], key=lambda v: scans[k][str(v)])[:3] or [BASE[k]]
            for k in top}
    grid = [dict(zip(top, combo)) for combo in product(*[keep[k] for k in top])]
    run_all([(c, t, COARSE) for c in grid for t in FIT])
    rep['C_grid_5deg'] = {'factors': top, 'influence': influence, 'levels': keep,
                          'fit_rms': {json.dumps(c): score(c, FIT, COARSE) for c in grid}}
    save()
    # A'. confirmation at the fine step: baseline plus the 3 best periodic configurations at 5 deg
    pool = {json.dumps(c): score(c, FIT, COARSE) for c in cfgs+grid}
    ranked = [json.loads(c) for c, v in sorted(pool.items(), key=lambda kv: kv[1] if kv[1] is not None else big)
              if v is not None][:N_CONFIRM]
    conf = [{}] + [c for c in ranked if c != {}]
    run_all([(c, t, FINE) for c in conf for t in FIT])
    fine = {json.dumps(c): score(c, FIT, FINE) for c in conf}
    steps = {json.dumps(c): {f'{t:.3f}': (run(c, t, FINE)['cp_last3'] or 0)-(run(c, t, COARSE)['cp_last3'] or 0) for t in FIT}
             for c in conf}
    rep['A2_confirm_2.5deg'] = {'fit_rms_2.5deg': fine, 'cp_change_5_to_2.5deg': steps}
    save()
    # D. choice by fit RMS at 2.5 deg, then the held-out points once (and the baseline, for comparison)
    okf = {c: v for c, v in fine.items() if v is not None}
    best = json.loads(min(okf, key=okf.get)) if okf else None
    if best is None:
        rep['D_best'] = 'no configuration periodic at every fit point at 2.5 deg: calibration not determined'
    else:
        run_all([(c, t, FINE) for c in ([best] if best == {} else [best, {}]) for t in HELD])
        held = [run(best, t, FINE) for t in HELD]
        held_rms, fit_rms = score(best, HELD, FINE), okf[json.dumps(best)]
        errs = [r['cp_last3']-r['measured'] if r['ok'] else None for r in held]
        g = {'G1_all_periodic': all(r['ok'] and r['periodic'] for r in held),
             'G2_held_rms_le_0.03': held_rms is not None and held_rms <= .03,
             'G3_each_held_within_0.05': all(e is not None and abs(e) <= .05 for e in errs),
             'G4_held_rms_le_2x_fit': held_rms is not None and held_rms <= 2*fit_rms}
        g['PASS'] = all(g.values())
        hb = [run({}, t, FINE) for t in HELD]
        rep['D_best'] = {'config': {**BASE, **best}, 'fit_rms_2.5deg': fit_rms, 'held_rms_2.5deg': held_rms,
                         'held_points': {f'{r["tsr"]:.3f}': {'cp': r.get('cp_last3'), 'measured': r['measured'],
                                                              'periodic': r['periodic']} for r in held},
                         'baseline_held_points': {f'{r["tsr"]:.3f}': {'cp': r.get('cp_last3'), 'periodic': r['periodic']} for r in hb},
                         'baseline_held_rms_2.5deg': score({}, HELD, FINE), 'gates': g}
    rep['finished'] = time.strftime('%Y-%m-%d %H:%M:%S')
    rep['hours'] = (time.time()-t0)/3600
    save()
    print(json.dumps(rep.get('D_best'), indent=1, default=str), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(wait='wait' in a, smoke='smoke' in a)
