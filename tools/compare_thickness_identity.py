"""Measure the numerical loft change caused by exact rational arc representation."""
import copy
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import load_design
from reproduce_blade import Blade, mesh_checks
from analyze_iges_baseline import IGES
from compare_native_loft import equations


def main():
    out = ROOT/'output/native_loft_reconstruction/thick04identity'
    target = out/'identity_comparison.json'
    if target.exists():
        raise FileExistsError('Preserve the previous identity comparison')
    inputs = json.loads((out/'inputs.json').read_text())
    default = load_design()
    if not inputs['force_rational_arcs'] or inputs['design']['parameters'] != default['parameters']:
        raise ValueError('This test requires the baseline design through the rational path')
    old = equations(IGES(ROOT/'reports/helical_baseline/source_sketches/rotor_recheck.igs'))
    new = equations(IGES(out/'reconstructed_blade.igs'), [55, 89])
    new['surfaces'] = {str(a): new['surfaces'][str(b)] for a, b in [(63, 55), (101, 89)]}
    (out/'identity_surface_equations.json').write_text(json.dumps(new, indent=2))
    candidate = Blade(out/'identity_surface_equations.json')
    reference = copy.copy(candidate); reference.data = old
    errors = []
    rng = np.random.default_rng(20261104)
    for sid in [63, 101]:
        def sample(blade, u, v):
            lo, hi, bot, top = blade.data['surfaces'][str(sid)]['parameter_bounds']
            return blade.grid(sid, lo+(hi-lo)*np.array(u), bot+(top-bot)*np.array(v))
        u, v = np.linspace(0, 1, 101), np.linspace(0, 1, 97)
        errors.extend(np.linalg.norm(sample(candidate, u, v)-sample(reference, u, v), axis=-1).ravel().tolist())
        for a, b in rng.random((1000, 2)):
            errors.append(float(np.linalg.norm(sample(candidate, [a], [b])-sample(reference, [a], [b]))))
    meshes = []
    for n in [201, 401]:
        a, af = candidate.mesh(n, n); b, bf = reference.mesh(n, n)
        aa, bb = mesh_checks(a, af), mesh_checks(b, bf)
        if not all(row['all_edges_have_two_faces'] and row['consistent_edge_orientation'] for row in [aa, bb]):
            raise RuntimeError('Closed mesh check failed')
        meshes.append({'resolution': n, 'candidate': aa, 'reference': bb,
            'volume_difference_mm3': aa['volume_mm3']-bb['volume_mm3']})
    report = {'sample_count': len(errors), 'sampled_max_distance_mm': max(errors),
        'sampled_rms_distance_mm': float(np.sqrt(np.mean(np.square(errors)))),
        'sampled_tolerance_mm': 1e-4, 'passed': max(errors) <= 1e-4, 'meshes': meshes,
        'method': 'Corresponding normalized side-patch parameters, no best-fit alignment; 101x97 grid plus 1000 seeded random samples per side. The rational path changes native parameter domains slightly.',
        'scope': 'Numerical representation-control experiment only. Ordinary k_t=1 retains original arcs and passes the stricter 1e-6 mm baseline comparison. No global Hausdorff bound or full-domain thickness feasibility is claimed.'}
    target.write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in ['passed', 'sample_count', 'sampled_max_distance_mm', 'sampled_rms_distance_mm']}, indent=2))
    if not report['passed']:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
