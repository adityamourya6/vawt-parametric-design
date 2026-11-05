"""Compare a new native loft export with the preserved fresh-CAD blade export.

Uses corresponding NURBS coordinates on both trimmed side patches, plus trim
curve checks and like-for-like closed meshes. This is sampled verification,
not a global Hausdorff-distance bound or a CFD/physical validation.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reproduce_blade import Blade, mesh_checks
from analyze_iges_baseline import IGES


def equations(iges, surface_ids=(63, 101)):
    result = {'surfaces': {}}
    for sid in surface_ids:
        entity = iges.e[sid]
        if entity['type'] != 128 or entity['transform'] != 0:
            raise ValueError('Expected world-coordinate NURBS side patches')
        values = entity['values']
        k1, k2, du, dv = map(int, values[1:5])
        i = 10
        ku = values[i:i+k1+du+2]; i += k1+du+2
        kv = values[i:i+k2+dv+2]; i += k2+dv+2
        count = (k1+1)*(k2+1)
        weights = np.array(values[i:i+count]).reshape(k2+1, k1+1).T; i += count
        poles = np.array(values[i:i+3*count]).reshape(k2+1, k1+1, 3).transpose(1, 0, 2); i += 3*count
        result['surfaces'][str(sid)] = {'source_transform_id': 0, 'degree_u': du, 'degree_v': dv,
            'knots_u': ku, 'knots_v': kv, 'weights': weights.tolist(),
            'control_points_mm': poles.tolist(), 'parameter_bounds': values[i:i+4]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    args = parser.parse_args()
    if not args.run.isalnum():
        parser.error('Run name must be alphanumeric')
    out = ROOT / 'output/native_loft_reconstruction' / args.run
    if (out / 'comparison.json').exists():
        raise FileExistsError('Preserve previous comparison reports')
    reference_path = ROOT / 'reports/helical_baseline/source_sketches/rotor_recheck.igs'
    candidate_path = out / 'reconstructed_blade.igs'
    reference, candidate = IGES(reference_path), IGES(candidate_path)
    ref_eq, new_eq = equations(reference), equations(candidate)
    (out / 'surface_equations.json').write_text(json.dumps(new_eq, indent=2))
    report = {'reference': str(reference_path.relative_to(ROOT)), 'candidate': str(candidate_path.relative_to(ROOT)),
        'reference_sha256': hashlib.sha256(reference_path.read_bytes()).hexdigest(),
        'candidate_sha256': hashlib.sha256(candidate_path.read_bytes()).hexdigest(),
        'method': 'Corresponding normalized parameters on matching side-patch topology; no best-fit alignment. 101 x 97 grid and 1000 seeded random points per patch. Trim curves sampled at 501 points each.',
        'surfaces': [], 'trim_curves': [], 'mesh_comparisons': [],
        'limitations': 'Sampled distances are not a global Hausdorff bound. Native validity applies to candidate only. Mesh volume differences are not independent native-kernel volume differences. No CFD or physical validation.'}
    rng = np.random.default_rng(20261104)
    cloud_ref, cloud_new, all_errors = [], [], []
    for sid in [63, 101]:
        a, b = ref_eq['surfaces'][str(sid)], new_eq['surfaces'][str(sid)]
        if (a['degree_u'], a['degree_v'], np.shape(a['weights'])) != (b['degree_u'], b['degree_v'], np.shape(b['weights'])):
            raise ValueError('Surface correspondence changed; inspect topology')
        if not np.allclose(a['parameter_bounds'], b['parameter_bounds'], atol=1e-10, rtol=0):
            raise ValueError('Surface domains differ')
        u, v = np.linspace(0, 1, 101), np.linspace(0, 1, 97)
        def sample(g, spec, uu, vv):
            x0, x1, y0, y1 = spec['parameter_bounds']
            return g.nurbs_surface(sid, u=x0+(x1-x0)*uu, vv=y0+(y1-y0)*vv)[0]
        p, q = sample(reference, a, u, v), sample(candidate, b, u, v)
        cloud_ref.append(p.reshape(-1, 3)); cloud_new.append(q.reshape(-1, 3))
        errors = np.linalg.norm(p-q, axis=-1).ravel().tolist()
        for uu, vv in rng.random((1000, 2)):
            errors.append(float(np.linalg.norm(sample(reference, a, np.array([uu]), np.array([vv])) - sample(candidate, b, np.array([uu]), np.array([vv])))))
        all_errors.extend(errors)
        report['surfaces'].append({'surface_id': sid, 'sample_count': len(errors), 'max_distance_mm': max(errors),
            'rms_distance_mm': float(np.sqrt(np.mean(np.square(errors)))),
            'max_control_point_difference_mm': float(np.linalg.norm(np.array(a['control_points_mm'])-np.array(b['control_points_mm']), axis=-1).max()),
            'max_knot_difference': max(float(np.max(np.abs(np.array(a[k])-np.array(b[k])))) for k in ['knots_u', 'knots_v']),
            'max_weight_difference': float(np.max(np.abs(np.array(a['weights'])-np.array(b['weights']))))})
    # All four trimmed faces use the same boundary topology in these exports.
    for face in [31, 61, 99, 137]:
        refs, news = reference.boundary_curves(face), candidate.boundary_curves(face)
        if len(refs) != len(news) or not refs:
            raise ValueError('Trim boundary topology differs')
        for old, new in zip(refs, news):
            p, q = reference.curve(old, 501), candidate.curve(new, 501)
            if p.shape != q.shape:
                raise ValueError('Trim curve correspondence differs')
            report['trim_curves'].append({'face': face, 'reference_curve': old, 'candidate_curve': new,
                'sample_count': len(p), 'max_distance_mm': float(np.linalg.norm(p-q, axis=1).max())})
    new_blade = Blade(out / 'surface_equations.json')
    ref_blade = copy.copy(new_blade); ref_blade.data = ref_eq
    for n in [201, 401]:
        vertices_ref, faces_ref = ref_blade.mesh(n, n)
        vertices_new, faces_new = new_blade.mesh(n, n)
        old, new = mesh_checks(vertices_ref, faces_ref), mesh_checks(vertices_new, faces_new)
        if not all(x['all_edges_have_two_faces'] and x['consistent_edge_orientation'] for x in [old, new]):
            raise ValueError('Closed oriented mesh check failed')
        report['mesh_comparisons'].append({'resolution_per_patch': n, 'reference': old, 'candidate': new,
            'volume_difference_mm3': new['volume_mm3']-old['volume_mm3'],
            'volume_difference_percent': 100*(new['volume_mm3']/old['volume_mm3']-1)})
    p, q = np.concatenate(cloud_ref), np.concatenate(cloud_new)
    report.update(sample_count=len(all_errors), max_distance_mm=max(all_errors),
        rms_distance_mm=float(np.sqrt(np.mean(np.square(all_errors)))),
        sampled_reference_envelope_mm=[p.min(0).tolist(), p.max(0).tolist()],
        sampled_candidate_envelope_mm=[q.min(0).tolist(), q.max(0).tolist()])
    report['passed'] = report['max_distance_mm'] < 1e-6 and max(x['max_distance_mm'] for x in report['trim_curves']) < 1e-6
    (out / 'comparison.json').write_text(json.dumps(report, indent=2))
    print(json.dumps({key: report[key] for key in ['passed', 'sample_count', 'max_distance_mm', 'rms_distance_mm']}, indent=2))
    if not report['passed']:
        raise SystemExit('Sampled baseline comparison failed')


if __name__ == '__main__':
    main()
