"""Bound the radius of a validated native blade with horizontal planar caps."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.interpolate import BSpline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analyze_iges_baseline import IGES
from compare_native_loft import equations


def radial_upper(spec, refinements=3):
    """Positive rational B-splines lie in their Cartesian control-point hull.

    Knot insertion preserves the surface while tightening that conservative
    bound. Only full, clamped parameter domains are supported here.
    """
    w = np.array(spec['weights'])
    cp = np.array(spec['control_points_mm'])
    if not np.all(np.isfinite(cp)) or not np.all(np.isfinite(w)) or np.any(w <= 0):
        raise ValueError('Positive finite rational weights and finite poles required')
    ku, kv = np.array(spec['knots_u']), np.array(spec['knots_v'])
    du, dv = spec['degree_u'], spec['degree_v']
    domain = [ku[du], ku[-du-1], kv[dv], kv[-dv-1]]
    if not np.allclose(domain, spec['parameter_bounds'], atol=1e-13, rtol=0):
        raise ValueError('Trimmed subdomains require separate bounding support')
    homogeneous = np.concatenate([cp*w[..., None], w[..., None]], axis=-1)
    history = []
    for level in range(refinements+1):
        points = homogeneous[..., :3]/homogeneous[..., 3, None]
        history.append(float(np.hypot(points[..., 0], points[..., 2]).max()))
        if level == refinements:
            break
        for axis, knots, degree in [(0, ku, du), (1, kv, dv)]:
            unique = np.unique(knots)
            spline = BSpline(knots, homogeneous, degree, axis=axis)
            for midpoint in (unique[:-1]+unique[1:])/2:
                spline = spline.insert_knot(float(midpoint))
            homogeneous = np.moveaxis(spline.c, 0, axis)
            if axis == 0:
                ku = spline.t
            else:
                kv = spline.t
    return history


def sampled_radius(spec, n):
    w, cp = np.array(spec['weights']), np.array(spec['control_points_mm'])
    u0, u1, v0, v1 = spec['parameter_bounds']
    bu = BSpline(spec['knots_u'], np.eye(w.shape[0]), spec['degree_u'])(np.linspace(u0, u1, n))
    bv = BSpline(spec['knots_v'], np.eye(w.shape[1]), spec['degree_v'])(np.linspace(v0, v1, n))
    den = bu@w@bv.T
    x = (bu@(w*cp[..., 0])@bv.T)/den
    z = (bu@(w*cp[..., 2])@bv.T)/den
    return float(np.hypot(x, z).max())


def classify_radius(lower, upper, limit, guard=1e-7):
    if not np.all(np.isfinite([lower, upper, guard])) or guard < 0 or lower < 0 or upper < lower-guard:
        raise ValueError('Invalid radial bounds')
    if limit is None:
        return 'pending_limit'
    if not np.isfinite(limit) or limit <= 0:
        raise ValueError('Radius limit must be positive and finite')
    return ('outside' if lower-guard > limit else
            'inside_conservative_bound' if upper <= limit else 'inconclusive')


def screen(run, report_name='envelope.json', min_refinements=3):
    if type(min_refinements) is not int or min_refinements not in [3, 4, 5]:
        raise ValueError('Initial refinement count must be 3, 4 or 5')
    out = ROOT/'output/native_loft_reconstruction'/run
    if Path(report_name).name != report_name or Path(report_name).suffix != '.json':
        raise ValueError('Envelope report must be a JSON filename without directories')
    target = out/report_name
    if target.exists():
        raise FileExistsError('Preserve the existing envelope record')
    validation = json.loads((out/'validation.json').read_text())
    if validation['solid']['body_count'] != 1 or validation['solid']['fault_count'] != 0 or not validation['solid']['rebuild_result']:
        raise ValueError('Envelope bound requires a rebuilt, valid single native solid')
    iges = IGES(out/'reconstructed_blade.igs')
    faces = [e for e in iges.e.values() if e['type'] == 144]
    if len(faces) < 3:
        raise ValueError('Expected side faces and two horizontal planar caps')
    cap_heights, side_ids = [], []
    for sid in [int(e['values'][1]) for e in faces]:
        if iges.e[sid]['type'] != 128:
            raise ValueError('Unsupported exported surface type for radial bound')
        points, meta = iges.nurbs_surface(sid, n=3)
        if np.ptp(points[..., 1]) <= 1e-7:
            if meta['degree_u'] != 1 or meta['degree_v'] != 1:
                raise ValueError('Cap supporting surface is not a supported horizontal plane')
            cap_heights.append(float(points[0, 0, 1]))
        else:
            if abs(points[..., 1].min()) > 1e-5 or abs(points[..., 1].max()-410.) > 1e-5:
                raise ValueError('Side patch does not span the fixed height')
            side_ids.append(sid)
    if len(cap_heights) != 2 or not side_ids or not np.allclose(sorted(cap_heights), [0., 410.], atol=1e-7, rtol=0):
        raise ValueError('Cap heights do not match fixed height')
    specs = equations(iges, side_ids)['surfaces']
    samples, hulls = {}, {}
    for sid, spec in specs.items():
        samples[sid] = [sampled_radius(spec, n) for n in [61, 121, 241]]
        hulls[sid] = radial_upper(spec, min_refinements)
    lower = max(max(values) for values in samples.values())
    guard = 1e-7
    upper = max(values[-1] for values in hulls.values())+guard
    limit = validation.get('outer_radius_limit_mm')
    state = classify_radius(lower, upper, limit, guard)
    refinement_rounds = min_refinements
    while state == 'inconclusive' and refinement_rounds < 5:
        refinement_rounds += 1
        hulls = {sid: radial_upper(spec, refinement_rounds) for sid, spec in specs.items()}
        upper = max(values[-1] for values in hulls.values())+guard
        state = classify_radius(lower, upper, limit, guard)
    report = {'status': state, 'outer_radius_limit_mm': limit,
        'sampled_radius_mm': lower, 'conservative_radius_upper_mm': upper,
        'sampling_resolutions': [61, 121, 241], 'sampled_radii_by_side_mm': samples,
        'control_hull_upper_by_refinement_mm': hulls, 'floating_point_guard_mm': guard,
        'cap_heights_mm': cap_heights, 'side_surface_ids': side_ids, 'refinement_rounds': refinement_rounds,
        'method': f'Positive-weight NURBS convex-hull bounds tightened by midpoint knot insertion, initially {min_refinements} rounds per direction and up to five for inconclusive limits. A valid closed solid with full-height side patches and horizontal planar caps places cap interiors inside their boundary convex hull; the side bound therefore covers the caps too.',
        'scope': 'Radial envelope of one native blade. Does not validate blade spacing, support contact, CFD or performance.'}
    if upper < lower-guard:
        raise ValueError('Inconsistent radial bounds')
    target.write_text(json.dumps(report, indent=2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    parser.add_argument('--report-name', default='envelope.json')
    parser.add_argument('--min-refinements', type=int, choices=[3, 4, 5], default=3)
    args = parser.parse_args()
    if not args.run.isalnum():
        parser.error('Run name must be alphanumeric')
    print(json.dumps(screen(args.run, args.report_name, args.min_refinements), indent=2))
