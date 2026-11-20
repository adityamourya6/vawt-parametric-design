"""Multi-design ordering test: does a fast evaluator rank actual helical designs like 2D CFD does?

Preregistration: output/ordering_test/20261121/PREREGISTRATION.md
Reference: SU2 2D URANS on each design's exact mid-height CAD section at its 6 m/s operating Reynolds
number. TSR and Cp use each design's outer swept radius R_ref, as the design study does.
Usage: python -m aero.ordering_test prepare | run | polars | qblade | evaluate
"""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from aero import su2_rotor2d as s2
from aero.su2_rotor_campaign import history_steps

SECTIONS = Path('output/aero_foundation/20261109/accepted_sections')
OUTPUT = Path('output/ordering_test/20261121')
DESIGNS = ('doe1105base', 'doe1105c02', 'doe1105c03', 'doe1105c05', 'doe1105c08')
TSRS = (1.5, 2.0)
STATION = 8
WIND, NU = 6., 1.5e-5
REVS = 10


def geometry(design):
    source = SECTIONS/f'{design}.json'
    data = json.loads(source.read_text())
    fn, r_qc, info = s2.cad_section_shapes(source, STATION)
    c = info['chord_m']
    return {'source': source, 'shape_fn': fn, 'r_qc_chords': r_qc, 'chord_m': c,
            'r_ref_m': data['reference_geometry']['radius_m'], 'r_ref_chords': data['reference_geometry']['radius_m']/c,
            'info': info}


RE_CHECK = 3.6e5   # Reynolds-robustness cases of the reference ordering (TSR 1.5 only)


def case_spec(design, tsr_ref, reynolds=None):
    g = geometry(design)
    omega = tsr_ref*WIND/g['r_ref_m']
    reynolds = reynolds or omega*g['info']['qc_radius_m']*g['chord_m']/NU  # omega * r_qc * c / nu
    tsr_qc = tsr_ref*g['r_qc_chords']/g['r_ref_chords']             # same omega, TSR on the qc radius
    return {'design': design, 'tsr_ref': tsr_ref, 'tsr_qc': tsr_qc, 'reynolds_omegaRc': reynolds,
            'r_qc_chords': g['r_qc_chords'], 'r_ref_chords': g['r_ref_chords'],
            'cp_ref_factor': g['r_qc_chords']/g['r_ref_chords']}   # Cp_ref = Cp_qc * r_qc / r_ref


def name(design, tsr, reynolds=None):
    return f'{design}_tsr{tsr:.1f}'+('' if reynolds is None else f'_re{int(reynolds)}')


def all_keys():
    return [(d, t, None) for d in DESIGNS for t in TSRS]+[(d, 1.5, RE_CHECK) for d in DESIGNS]


def mesh(design):
    folder = OUTPUT/'meshes'/design
    if not (folder/'mesh.su2').exists():
        g = geometry(design)
        rep = s2.build_mesh(folder, g['r_qc_chords'], None, shape_fn=g['shape_fn'])
        rep.update({'cad_section': g['info'], 'pitch_le_out_deg': None})
        (folder/'mesh_report.json').write_text(json.dumps(rep, indent=1)+'\n')
    return folder


def prepare_all():
    out = {}
    for d in DESIGNS:
        rep = json.loads((mesh(d)/'mesh_report.json').read_text())
        out[d] = {'cells': rep['cells'], 'min_scaled_jacobian': rep['min_scaled_jacobian'],
                  'chord_over_radius': rep['chord_over_radius'],
                  'cases': {t: case_spec(d, t) for t in TSRS}}
    (OUTPUT/'cases_plan.json').write_text(json.dumps(out, indent=1, default=str)+'\n')
    return out


def run_one(key, threads=8):
    design, tsr, reynolds = key
    folder = OUTPUT/'cases'/name(design, tsr, reynolds)
    if (folder/'done.json').exists():
        return
    spec = case_spec(design, tsr, reynolds)
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(mesh(design)/'mesh.su2', folder/'mesh.su2')
    case = s2.write_config(folder, spec['r_qc_chords'], spec['tsr_qc'], spec['reynolds_omegaRc'],
                           dphi_deg=2., revolutions=REVS, inner_iter=20, cfl=100.)
    case.update({'spec': spec})
    (folder/'case.json').write_text(json.dumps(case, indent=1)+'\n')
    status = s2.run(folder, threads=threads)
    status['history_steps'], status['expected_steps'] = history_steps(folder), case['steps']
    ok = status['returncode'] == 0 and status['history_steps'] == status['expected_steps']
    for f in folder.glob('restart_flow_*.dat'):
        f.unlink()
    (folder/'mesh.su2').unlink(missing_ok=True)
    (folder/('done.json' if ok else 'failed.json')).write_text(json.dumps(status, indent=1)+'\n')
    print({'case': folder.name, 'ok': ok, **status}, flush=True)


def run_all(workers=2):
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run_one, all_keys()))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'prepare':
        print(json.dumps(prepare_all(), indent=1, default=str))
    elif cmd == 'run':
        run_all()
