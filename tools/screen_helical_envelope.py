"""Bound the radius of a validated four-face native blade, including its caps."""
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


def screen(run):
    out = ROOT/'output/native_loft_reconstruction'/run
    target = out/'envelope.json'
    if target.exists():
        raise FileExistsError('Preserve the existing envelope record')
    validation = json.loads((out/'validation.json').read_text())
    if validation['solid']['body_count'] != 1 or validation['solid']['fault_count'] != 0 or not validation['solid']['rebuild_result']:
        raise ValueError('Envelope bound requires a rebuilt, valid single native solid')
    iges = IGES(out/'reconstructed_blade.igs')
    faces = [e for e in iges.e.values() if e['type'] == 144]
    if len(faces) != 4 or set(int(e['values'][1]) for e in faces) != {3, 33, 63, 101}:
        raise ValueError('Expected two side faces and two horizontal planar caps')
    cap_heights = []
    for sid in [3, 33]:
        points, meta = iges.nurbs_surface(sid, n=3)
        if meta['degree_u'] != 1 or meta['degree_v'] != 1 or np.ptp(points[..., 1]) > 1e-7:
            raise ValueError('Cap supporting surface is not a horizontal plane')
        cap_heights.append(float(points[0, 0, 1]))
    if not np.allclose(sorted(cap_heights), [0., 410.], atol=1e-7, rtol=0):
        raise ValueError('Cap heights do not match fixed height')
    specs = equations(iges)['surfaces']
    samples, hulls = {}, {}
    for sid, spec in specs.items():
        samples[sid] = [sampled_radius(spec, n) for n in [61, 121, 241]]
        hulls[sid] = radial_upper(spec)
    lower = max(max(values) for values in samples.values())
    guard = 1e-7
    upper = max(values[-1] for values in hulls.values())+guard
    limit = validation.get('outer_radius_limit_mm')
    state = classify_radius(lower, upper, limit, guard)
    report = {'status': state, 'outer_radius_limit_mm': limit,
        'sampled_radius_mm': lower, 'conservative_radius_upper_mm': upper,
        'sampling_resolutions': [61, 121, 241], 'sampled_radii_by_side_mm': samples,
        'control_hull_upper_by_refinement_mm': hulls, 'floating_point_guard_mm': guard,
        'cap_heights_mm': cap_heights,
        'method': 'Positive-weight NURBS convex-hull bounds tightened by three midpoint-knot insertions in each direction. A valid closed four-face solid with horizontal caps places cap interiors inside their boundary convex hull; the side bound therefore covers the caps too.',
        'scope': 'Radial envelope of one native blade. Does not validate blade spacing, support contact, CFD or performance.'}
    if upper < lower-guard:
        raise ValueError('Inconsistent radial bounds')
    target.write_text(json.dumps(report, indent=2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    args = parser.parse_args()
    if not args.run.isalnum():
        parser.error('Run name must be alphanumeric')
    print(json.dumps(screen(args.run), indent=2))
