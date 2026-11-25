"""Where does the baseline reach peak power? Fluent TSR sweep (preregistration:
output/rotor_validation/20261123/peak_tsr/PREREGISTRATION.md).

Uses the existing baseline GPU runs (TSR 1.25, 1.5; 1.8 from aero/fluent3d_tsr18.py) and adds TSR 1.0 and 2.1.
Bracketing: if the highest Cp is at the lowest TSR run, TSR 0.75 is added; if at the highest, TSR 2.4 is added
(at most one extension each way). Peak TSR and Cp are then estimated by a parabola through the best point and its
two neighbours (an estimate). Same mesh, case and settings as the other baseline runs; waits for all queued Fluent work.
Post-hoc extension A14b (user, 2026-11-25: "Yes, run TSR 0.5"): TSR 0.5 added because the best Cp was at 0.75.
Usage: python -m aero.fluent3d_peak_tsr [--extra 0.5]
"""
import json
import time
from pathlib import Path

import numpy as np

from aero import fluent3d_queue as fq

ROOT = fq.ROOT
OUT = ROOT/'output/rotor_validation/20261123/peak_tsr'
D = ROOT/'output/rotor_validation/20261121/fluent3d'
NAME = 'doe1105base'
FIRST, LOW_EXT, HIGH_EXT = (1.0, 2.1), .75, 2.4
fq.D, fq.SECTIONS = D, ROOT/'output/aero_foundation/20261109/accepted_sections'
fq.STATUS = OUT/'queue_status.json'


def busy():
    return any(m in c for _, c in fq._procs('python.exe')
               for m in ('fluent3d_queue_three', 'fluent3d_strut_pilot', 'fluent3d_tsr18'))


def point(tsr):
    st = D/f'runs/{NAME}_tsr{float(tsr)}_gpu/status.json'
    ok, _ = fq.complete(D/f'runs/{NAME}_tsr{float(tsr)}_gpu')
    if not ok:
        return None
    s = json.loads(st.read_text())
    return {'cp': s['cp_last3'], 'settled': s.get('settled'), 'ripple': float(np.mean(s['ripple_dcq_per_rev'][-3:]))}


def run(tsr):
    if point(tsr) is None:
        fq.log(stage=f'run {NAME} TSR {tsr}')
        fq.run(NAME, D/f'solve_{NAME}/{NAME}.cas.h5', tsr)
    return point(tsr)


def main(extra=()):
    OUT.mkdir(parents=True, exist_ok=True)
    fq.log(stage='waiting for queued Fluent work (proof test, strut pilot, TSR 1.8)')
    while busy():
        time.sleep(120)
    pts = {t: point(t) for t in (1.25, 1.5, 1.8)}
    for t in FIRST:
        pts[t] = run(t)
    good = {t: p for t, p in pts.items() if p}
    best = max(good, key=lambda t: good[t]['cp'])
    if best == min(good):
        pts[LOW_EXT] = run(LOW_EXT)
    elif best == max(good):
        pts[HIGH_EXT] = run(HIGH_EXT)
    for t in extra:                                   # A14b post-hoc extension
        pts[t] = run(t)
    good = {t: p for t, p in sorted(pts.items()) if p}
    ts = sorted(good)
    best = max(ts, key=lambda t: good[t]['cp'])
    rep = {'label': 'baseline, 3D CFD on the GPU solver, blades only, not validated (Fluent under-predicts Cheng by 0.22)',
           'points': {str(t): good[t] for t in ts}, 'best_run_tsr': best, 'best_run_cp': good[best]['cp']}
    i = ts.index(best)
    if 0 < i < len(ts)-1:
        x = np.array(ts[i-1:i+2]); y = np.array([good[t]['cp'] for t in x])
        a, b, c = np.polyfit(x, y, 2)
        if a < 0:
            rep['peak_estimate'] = {'tsr': float(-b/(2*a)), 'cp': float(c-b*b/(4*a)), 'method': 'parabola through best and neighbours (estimate)'}
    else:
        rep['peak_estimate'] = {'note': f'highest Cp at the edge of the tested range (TSR {best}); peak not bracketed'}
    (OUT/'results.json').write_text(json.dumps(rep, indent=1)+'\n')
    fq.log(result=rep)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--extra', type=float, nargs='*', default=[])
    main(tuple(ap.parse_args().extra))
