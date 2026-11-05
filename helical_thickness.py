"""Exact affine thickness deformation of the three recovered input profiles.

The fixed chord runs from the sharp guide anchor to the farthest baseline
boundary point. Chordwise coordinates stay fixed; normal coordinates, including
camber relative to that chord line, are multiplied by k_t.
"""
import copy
import math

import numpy as np
from numpy.polynomial import Polynomial
from scipy.interpolate import BSpline, PPoly

from profile_placement import curve


def arc_as_nurbs(arc):
    """Represent an arc exactly using rational quadratic spans <= 90 degrees."""
    sweep = math.radians(arc['signed_sweep_deg'])
    pieces = max(1, math.ceil(abs(sweep)/(math.pi/2)))
    angles = math.radians(arc['start_angle_deg'])+np.linspace(0., sweep, pieces+1)
    centre, radius = np.array(arc['centre_mm']), arc['radius_mm']
    cp, weights = [], []
    for index, (start, end) in enumerate(zip(angles[:-1], angles[1:])):
        mid, weight = (start+end)/2, math.cos((end-start)/2)
        points = [centre+radius*np.array([math.cos(start), math.sin(start)]),
                  centre+radius/weight*np.array([math.cos(mid), math.sin(mid)]),
                  centre+radius*np.array([math.cos(end), math.sin(end)])]
        cp.extend(points if index == 0 else points[1:])
        weights.extend([1., weight, 1.] if index == 0 else [weight, 1.])
    knots = [0.]*3+[value for j in range(1, pieces) for value in [j/pieces]*2]+[1.]*3
    return {'type': 'bspline', 'degree': 2, 'knots': knots, 'weights': weights,
        'control_points_mm': np.asarray(cp).tolist(), 'source': 'Exact rational quadratic conversion of recovered circular arc'}


def farthest_spline_point(segment):
    """Find stationary squared radius on every polynomial/rational knot span."""
    cp, w = np.array(segment['control_points_mm']), np.array(segment['weights'])
    knots, degree = np.array(segment['knots']), segment['degree']
    polys = [PPoly.from_spline((knots, values, degree)) for values in [cp[:, 0]*w, cp[:, 1]*w, w]]
    basis = BSpline(knots, np.column_stack([cp*w[:, None], w]), degree)
    candidates = []
    for i, (start, end) in enumerate(zip(knots[:-1], knots[1:])):
        if end <= start:
            continue
        x, y, weight = [Polynomial(poly.c[:, i][::-1]) for poly in polys]
        squared = x*x+y*y
        stationary = squared.deriv()*weight-2*squared*weight.deriv()
        parameters = [start, end]
        for root in stationary.roots():
            if abs(root.imag) < 1e-9 and -1e-12 <= root.real <= end-start+1e-12:
                parameters.append(start+float(np.clip(root.real, 0, end-start)))
        values = basis(parameters)
        candidates.extend(values[:, :2]/values[:, 2, None])
    points = np.asarray(candidates)
    return points[np.argmax(np.linalg.norm(points, axis=1))]


def chord_frame(profile):
    candidates = []
    for segment in profile['segments']:
        if segment['type'] == 'bspline':
            candidates.append(farthest_spline_point(segment))
        else:
            centre = np.array(segment['centre_mm'])
            start = math.radians(segment['start_angle_deg'])
            sweep = math.radians(segment['signed_sweep_deg'])
            angle = math.atan2(centre[1], centre[0])
            offset = (angle-start) % (2*math.pi) if sweep >= 0 else -((start-angle) % (2*math.pi))
            angles = [start, start+sweep]
            if abs(offset) <= abs(sweep)+1e-12:
                angles.append(start+offset)
            candidates.extend(centre+segment['radius_mm']*np.array([math.cos(t), math.sin(t)]) for t in angles)
    points = np.array(candidates)
    nose = points[np.argmax(np.linalg.norm(points, axis=1))]
    chord = float(np.linalg.norm(nose))
    if not np.isfinite(chord) or chord <= 0:
        raise ValueError('Invalid recovered chord')
    axis = nose/chord
    return {'axis': axis.tolist(), 'normal': [-float(axis[1]), float(axis[0])], 'chord_mm': chord, 'nose_mm': nose.tolist()}


def map_points(points, axis, scale, multiplier):
    axis = np.array(axis)
    normal = np.array([-axis[1], axis[0]])
    points = np.asarray(points)
    return scale*(points+(multiplier-1)*(points@normal)[..., None]*normal)


def deform_profiles(profiles, scale, multiplier, force_rational=False):
    if multiplier == 1 and not force_rational:
        # Keep the original circular-arc path exactly at the verified baseline.
        from helical_design import scale_profiles
        return scale_profiles(profiles, scale)
    result = copy.deepcopy(profiles)
    for original, profile in zip(profiles, result):
        frame = chord_frame(original)
        profile['thickness_frame'] = frame
        profile['segments'] = []
        for segment in original['segments']:
            new = arc_as_nurbs(segment) if segment['type'] == 'arc' else copy.deepcopy(segment)
            new['control_points_mm'] = map_points(new['control_points_mm'], frame['axis'], scale, multiplier).tolist()
            profile['segments'].append(new)
    return result


def thickness_metrics(profile, axis, n=501, stations=501):
    """Sample max upper-minus-lower gap at common chordwise coordinates."""
    axis = np.array(axis); normal = np.array([-axis[1], axis[0]])
    edges = []
    for segment in profile['segments']:
        points = curve(segment, n)@np.column_stack([axis, normal])
        edges.extend(zip(points[:-1], points[1:]))
    a, b = np.array([edge[0] for edge in edges]), np.array([edge[1] for edge in edges])
    lower, upper = min(a[:, 0].min(), b[:, 0].min()), max(a[:, 0].max(), b[:, 0].max())
    thickness = []
    for x in np.linspace(lower, upper, stations)[1:-1]:
        mask = ((a[:, 0] <= x) & (b[:, 0] > x)) | ((b[:, 0] <= x) & (a[:, 0] > x))
        aa, bb = a[mask], b[mask]
        if len(aa) < 2:
            raise ValueError('Incomplete profile at thickness station')
        ys = aa[:, 1]+(x-aa[:, 0])*(bb[:, 1]-aa[:, 1])/(bb[:, 0]-aa[:, 0])
        thickness.append(float(ys.max()-ys.min()))
    chord = float(upper-lower)
    return {'sampled_chord_mm': chord, 'sampled_max_thickness_mm': max(thickness), 'sampled_t_over_c': max(thickness)/chord}


def deformation_checks(originals, deformed, scale, multiplier):
    checks = []
    for original, new in zip(originals, deformed):
        frame = chord_frame(original)
        baseline = copy.deepcopy(original)
        baseline['segments'] = [arc_as_nurbs(s) if s['type'] == 'arc' else s for s in baseline['segments']]
        candidate = copy.deepcopy(new)
        candidate['segments'] = [arc_as_nurbs(s) if s['type'] == 'arc' else s for s in candidate['segments']]
        before = thickness_metrics(baseline, frame['axis'])
        after = thickness_metrics(candidate, frame['axis'])
        chord_error = abs(after['sampled_chord_mm']-scale*before['sampled_chord_mm'])
        ratio_error = abs(after['sampled_t_over_c']-multiplier*before['sampled_t_over_c'])
        if chord_error > 1e-7 or ratio_error > 1e-8:
            raise ValueError('Chord/thickness mapping verification failed')
        checks.append({'profile': original['name'], 'chord_frame': frame, 'baseline': before, 'deformed': after,
            'chord_error_mm': chord_error, 't_over_c_error': ratio_error,
            'normal_multiplier': multiplier, 'sampling_points_per_segment': 501, 'chordwise_stations': 501})
    return checks
