"""Separate guide-representation surface distance from UV parameter drift."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analyze_iges_baseline import IGES
from compare_native_loft import equations


class Surface:
    def __init__(self, spec):
        self.w = np.array(spec['weights'])
        self.cp = np.array(spec['control_points_mm'])*self.w[..., None]
        self.u = BSpline(spec['knots_u'], np.eye(self.w.shape[0]), spec['degree_u'])
        self.v = BSpline(spec['knots_v'], np.eye(self.w.shape[1]), spec['degree_v'])
        self.du, self.dv = self.u.derivative(), self.v.derivative()
        a, b, c, d = spec['parameter_bounds']
        self.origin = np.array([a, c]); self.scale = np.array([b-a, d-c])

    def value_jac(self, normalized):
        u, v = self.origin+np.asarray(normalized)*self.scale
        bu, bv, du, dv = self.u(u), self.v(v), self.du(u), self.dv(v)
        denominator = bu@self.w@bv
        numerator = np.einsum('i,j,ijc->c', bu, bv, self.cp)
        point = numerator/denominator
        derivative_u = (np.einsum('i,j,ijc->c', du, bv, self.cp)-point*(du@self.w@bv))/denominator
        derivative_v = (np.einsum('i,j,ijc->c', bu, dv, self.cp)-point*(bu@self.w@dv))/denominator
        return point, np.column_stack([derivative_u, derivative_v])*self.scale


def main():
    out = ROOT/'output/native_loft_reconstruction/twist06identity'
    target = out/'closest_surface_comparison.json'
    if target.exists():
        raise FileExistsError('Preserve previous surface comparisons')
    before = equations(IGES(ROOT/'reports/helical_baseline/source_sketches/rotor_recheck.igs'))['surfaces']
    after = equations(IGES(out/'reconstructed_blade.igs'))['surfaces']
    rng = np.random.default_rng(20261104)
    grid = np.array([(u, v) for u in np.linspace(0, 1, 21) for v in np.linspace(0, 1, 17)])
    samples = np.concatenate([grid, rng.random((200, 2))])
    rows = []
    for sid in ['63', '101']:
        a, b = Surface(before[sid]), Surface(after[sid])
        for direction, source, destination in [('reference_to_candidate', a, b), ('candidate_to_reference', b, a)]:
            for uv in samples:
                point = source.value_jac(uv)[0]
                result = least_squares(lambda x: destination.value_jac(x)[0]-point,
                    np.clip(uv, 1e-12, 1-1e-12), jac=lambda x: destination.value_jac(x)[1],
                    bounds=([0., 0.], [1., 1.]), ftol=1e-12, xtol=1e-12, gtol=1e-12, max_nfev=100)
                if not result.success:
                    raise RuntimeError('Closest-patch projection did not converge')
                rows.append([direction, sid, *uv.tolist(), *result.x.tolist(), float(np.linalg.norm(result.fun))])
    errors = np.array([row[-1] for row in rows])
    report = {'sample_count': len(rows), 'max_sampled_projection_distance_mm': float(errors.max()),
        'rms_sampled_projection_distance_mm': float(np.sqrt(np.mean(errors**2))),
        'sampled_tolerance_mm': 1e-4, 'sampled_projection_passed': bool(errors.max() <= 1e-4),
        'method': 'Bidirectional constrained closest-point optimization on corresponding NURBS side patches, seeded by normalized UV. Per direction/patch: 21x17 grid including boundaries plus 200 seeded random points. Analytic rational-surface derivatives; no best-fit spatial alignment.',
        'scope': 'Converged sampled local projections are not a global Hausdorff-distance bound. Corresponding-UV differences are recorded separately and are not interchangeable with these geometric distances.'}
    target.write_text(json.dumps(report, indent=2))
    with (out/'closest_surface_samples.csv').open('w', newline='') as stream:
        writer = csv.writer(stream); writer.writerow(['direction', 'surface', 'source_u_normalized', 'source_v_normalized', 'target_u_normalized', 'target_v_normalized', 'distance_mm']); writer.writerows(rows)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
