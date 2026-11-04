"""Validate native spline coefficients and decode dimension references."""
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import BSpline

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/helical_baseline/source_sketches'


def main():
    profiles = {}
    for line in (OUT / 'native_detail.txt').read_text().splitlines():
        f = line.split('|')
        if f[0] == 'SKETCH':
            name = f[1]
            profiles[name] = {'cp': [], 'knots': []}
        elif f[0] == 'META':
            profiles[name]['dimension'], order, profiles[name]['control_point_count'], profiles[name]['knot_count'] = map(int, f[1:])
            profiles[name]['degree'] = order - 1
        elif f[0] == 'CP':
            profiles[name]['cp'].append(float(f[2]) * 1000)
        elif f[0] == 'KNOT':
            profiles[name]['knots'].append(float(f[2]))
    samples = {}
    for line in (OUT / 'native_profile_api_audit.txt').read_text().splitlines():
        f = line.split('|')
        if f[0] == 'SKETCH':
            name = f[1]
            samples[name] = []
        elif f[0] == 'SEGMENT':
            spline = int(f[2]) == 3
        elif f[0] == 'CURVE_POINT' and spline:
            samples[name].append([float(v) * 1000 for v in f[2:5]])
    for name, p in profiles.items():
        cp = np.array(p.pop('cp')).reshape(-1, p['dimension'])
        assert len(cp) == p['control_point_count']
        assert len(p['knots']) == p['knot_count']
        curve = BSpline(p['knots'], cp, p['degree'])
        err = np.linalg.norm(curve(np.linspace(0, 1, 201)) - samples[name], axis=1).max()
        assert err < 1e-8, (name, err)
        p['control_points_mm'] = cp.tolist()
        p['native_api_sample_max_error_mm'] = float(err)
    dimensions = {}
    features = {}
    for line in (OUT / 'native_dimension_refs.txt').read_text().splitlines():
        f = line.split('|')
        if f[0] == 'FEATURE':
            feature = f[1]
            features[feature] = {'type': f[2], 'parents': []}
        elif f[0] == 'PARENT':
            features[feature]['parents'].append(f[1])
        elif f[0] == 'DIM':
            dimension = f[1].split('@current_rotor')[0]
            dimensions[dimension] = {'system_value': float(f[2]), 'attached_points_mm': []}
        elif f[0] == 'XYZ':
            dimensions[dimension]['attached_points_mm'].append([float(v) * 1000 for v in f[1:]])
    checks = {}
    for name, dim in [('Sketch4', 'D2'), ('Sketch7', 'D4'), ('Sketch9', 'D1')]:
        d = dimensions[f'{dim}@{name}']
        a, b = np.array(d['attached_points_mm'])
        dist = float(np.linalg.norm(a - b))
        assert abs(dist - 98) < 1e-8
        checks[name] = {'dimension': f'{dim}@{name}', 'point_distance_mm': dist,
                        'sharp_corner_mm': a.tolist(), 'middle_spline_fit_point_mm': b.tolist()}
    result = {'units': 'mm', 'coordinate_frame': 'Native sketch coordinates; rotor world=(x,height,-y)',
              'splines': profiles, 'dimension_98_checks': checks, 'native_feature_dependencies': features,
              'limits': ['Exact native loft connector parameters are not returned by this audit.', 'No modified native loft or parameter perturbation has been validated.']}
    (OUT / 'native_construction_details.json').write_text(json.dumps(result, indent=2))
    print(json.dumps({'spline_errors_mm': {n: p['native_api_sample_max_error_mm'] for n, p in profiles.items()}, 'dimension_distances_mm': {n: d['point_distance_mm'] for n, d in checks.items()}}, indent=2))


if __name__ == '__main__':
    main()
