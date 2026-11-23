"""Amendment A7 (output/rotor_validation/20261123/fluent_three/PREREGISTRATION.md): Fluent on the 3 screen picks
(best power, lowest ripple, balanced), same pipeline and settings as the baseline GPU runs, then compared with them.

Reuses aero/fluent3d_queue.py unchanged by pointing its folders at this study. Resumable.
Usage: python -m aero.fluent3d_queue_three
"""
import json
import shutil
from pathlib import Path

import numpy as np

from aero import fluent3d_queue as fq
from aero import rotor3d_geometry as rg

ROOT = fq.ROOT
D = ROOT/'output/rotor_validation/20261123/fluent_three'
BASE = ROOT/'output/rotor_validation/20261121/fluent3d/runs'
PICKS = {'bo1004': ('d0f2df9cefbd7', 'power'), 'bo1019': ('d6183fccefdd9', 'balanced'), 's62': ('d71a1b8a7fac9', 'ripple')}
ORDER = ('bo1004', 's62', 'bo1019')

fq.D, fq.SECTIONS, fq.STATUS = D, D/'sections', D/'queue_status.json'
rg.SECTIONS = fq.SECTIONS


def geometry(name):
    """Screen sections (the same 17-station export QBlade used) -> sharp-TE domain STEP, as for the baseline."""
    src = ROOT/'output/screening/cases_v2'/PICKS[name][0]/'sections.json'
    dst = fq.SECTIONS/f'{name}.json'
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copyfile(src, dst)
    step = D/'geometry'/f'{name}_domain_sharp.step'
    if not step.exists():
        step.parent.mkdir(parents=True, exist_ok=True)
        R, H, chord = fq.dims(name)
        info = rg.build_domain(rg.design_blades(name, sharp=True), str(step), R, H, chord, sharp=True)
        (D/'geometry'/f'{name}_domain.json').write_text(json.dumps(info, indent=1, default=str)+'\n')
        fq.log(**{f'geometry_{name}': {'R_m': R, 'H_m': H, 'chord_max_m': chord}})
    return step


def compare():
    base = {t: json.loads((BASE/f'doe1105base_tsr{t}_gpu/status.json').read_text()) for t in fq.TSRS}
    b = {t: {'cp': base[t]['cp_last3'], 'ripple': float(np.mean(base[t]['ripple_dcq_per_rev'][-3:]))} for t in fq.TSRS}
    rep = {'label': '3D CFD on the GPU solver (SIMPLE), not validated; Fluent misses Cheng by 0.22', 'baseline': b, 'designs': {}}
    for n in ORDER:
        pts = {}
        for t in fq.TSRS:
            ok, why = fq.complete(D/f'runs/{n}_tsr{t}_gpu')
            if not ok:
                pts[t] = {'complete': False, 'why': why}
                continue
            s = json.loads((D/f'runs/{n}_tsr{t}_gpu/status.json').read_text())
            cp, rip = s['cp_last3'], float(np.mean(s['ripple_dcq_per_rev'][-3:]))
            pts[t] = {'complete': True, 'settled': s.get('settled'), 'cp': cp, 'ripple': rip, 'd_cp': cp-b[t]['cp'],
                      'ripple_ratio': rip/b[t]['ripple'], 'power_better': cp >= b[t]['cp']+.01,
                      'ripple_better': rip <= .9*b[t]['ripple'], 'ripple_not_worse': rip <= 1.1*b[t]['ripple']}
        done = all(p['complete'] for p in pts.values())
        role = PICKS[n][1]
        if not done:
            verdict = 'incomplete'
        elif role == 'power':
            verdict = all(p['power_better'] for p in pts.values())
        elif role == 'ripple':
            verdict = all(p['ripple_better'] for p in pts.values())
        else:
            verdict = all(p['power_better'] and p['ripple_not_worse'] for p in pts.values())
        rep['designs'][n] = {'screen_id': PICKS[n][0], 'role': role, 'points': {str(t): p for t, p in pts.items()},
                             'shown_better_than_baseline': verdict}
    (D/'results.json').write_text(json.dumps(rep, indent=1)+'\n')
    fq.log(comparison={n: v['shown_better_than_baseline'] for n, v in rep['designs'].items()})
    return rep


def main():
    (D/'runs').mkdir(parents=True, exist_ok=True)
    cases = {}
    for n in ORDER:
        fq.log(stage=f'geometry and mesh {n}')
        geometry(n)
        msh, size = fq.mesh(n)
        fq.log(**{f'mesh_used_{n}': f'{size} mm'})
        cases[n] = fq.prepare(n, msh)
    failed = []
    for t in fq.TSRS:
        for n in ORDER:
            fq.log(stage=f'run {n} TSR {t}')
            if not fq.run(n, cases[n], t):
                failed.append(f'{n} TSR {t}')
        compare()
    fq.log(stage='all runs complete and compared' if not failed else f'runs ended; NOT complete: {failed}')


if __name__ == '__main__':
    main()
