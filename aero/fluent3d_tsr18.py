"""Fluent at TSR 1.8 for the baseline and #1004 (preregistration: output/rotor_validation/20261123/tsr18/PREREGISTRATION.md).

Same pipeline, meshes and prepared cases as the existing GPU runs (amendment E / A7); only the rotor speed differs.
Waits until the 3-design queue and the strut pilot have finished (one Fluent licence session).
Usage: python -m aero.fluent3d_tsr18
"""
import json
import time
from pathlib import Path

import numpy as np

from aero import fluent3d_queue as fq

ROOT = fq.ROOT
OUT = ROOT/'output/rotor_validation/20261123/tsr18'
TSR = 1.8
RUNS = {'doe1105base': (ROOT/'output/rotor_validation/20261121/fluent3d', ROOT/'output/aero_foundation/20261109/accepted_sections'),
        'bo1004': (ROOT/'output/rotor_validation/20261123/fluent_three', ROOT/'output/rotor_validation/20261123/fluent_three/sections')}
fq.STATUS = OUT/'queue_status.json'


def busy():
    return any(m in c for _, c in fq._procs('python.exe') for m in ('fluent3d_queue_three', 'fluent3d_strut_pilot'))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fq.log(stage='waiting for the 3-design queue and the strut pilot')
    while busy():
        time.sleep(120)
    res = {}
    for name, (d, sections) in RUNS.items():
        fq.D, fq.SECTIONS = d, sections
        case = next((d/f'solve_{name}').glob(f'{name}.cas.h5'))
        fq.log(stage=f'run {name} TSR {TSR}')
        ok = fq.run(name, case, TSR)
        s = json.loads((d/f'runs/{name}_tsr{TSR}_gpu/status.json').read_text()) if ok else {}
        res[name] = {'complete': ok, 'settled': s.get('settled'), 'cp_last3': s.get('cp_last3'),
                     'ripple': float(np.mean(s['ripple_dcq_per_rev'][-3:])) if ok else None,
                     'run': str((d/f'runs/{name}_tsr{TSR}_gpu').relative_to(ROOT))}
    b, x = res['doe1105base'], res['bo1004']
    if b['complete'] and x['complete']:
        res['bo1004_minus_base_cp'] = x['cp_last3']-b['cp_last3']
        res['bo1004_better_at_1.8'] = x['cp_last3'] >= b['cp_last3']+.01
    res['label'] = '3D CFD on the GPU solver, not validated; same set-up as the TSR 1.25/1.5 runs'
    (OUT/'results.json').write_text(json.dumps(res, indent=1)+'\n')
    fq.log(result=res)


if __name__ == '__main__':
    main()
