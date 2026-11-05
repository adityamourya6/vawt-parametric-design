"""Analytic quadratic twist law and verifiable native equation-curve expressions."""
import math

import numpy as np

from profile_placement import frame, twist_angle_deg, twist_rate_deg


def guide_points(s, settings):
    return np.array([frame(float(value), settings)[0] for value in np.atleast_1d(s)])


def equation_expressions(settings):
    """Equation t goes upper-to-lower; length literals use guarded model mm.

    Unlike numerical sketch APIs, native equation strings are interpreted in
    document length units. The CAD adapter requires swMM before using these.
    """
    radius = settings['guide_radius_mm']
    height = settings['height_mm']
    phase = math.radians(settings['top_global_angle_deg'])
    twist = math.radians(settings['total_twist_deg'])
    a = settings.get('twist_distribution', 0.)
    angle = f'({phase:.17g}+{twist:.17g}*((1-({a:.17g}))*t+({a:.17g})*t^2))'
    return [f'{radius:.17g}*cos({angle})', f'{height:.17g}*(1-t)', f'{radius:.17g}*sin({angle})']


def check_guide_samples(points_mm, settings, tolerance_mm=1e-4):
    points = np.asarray(points_mm)
    s = points[:, 1]/settings['height_mm']
    if not np.all(np.isfinite(points)) or np.any(s < -1e-8) or np.any(s > 1+1e-8):
        raise ValueError('Guide samples leave the fixed height domain')
    expected = guide_points(np.clip(s, 0, 1), settings)
    errors = np.linalg.norm(points-expected, axis=1)
    radius_errors = np.abs(np.hypot(points[:, 0], points[:, 2])-settings['guide_radius_mm'])
    angles = np.degrees(np.unwrap(np.arctan2(points[:, 2], points[:, 0])))
    expected_angles = twist_angle_deg(s, settings)
    angles += 360*round(float((expected_angles[0]-angles[0])/360))
    angle_errors = np.abs(angles-expected_angles)
    report = {'sample_count': len(points), 'max_coordinate_error_mm': float(errors.max()),
        'rms_coordinate_error_mm': float(np.sqrt(np.mean(errors**2))),
        'max_radius_error_mm': float(radius_errors.max()), 'max_angle_error_deg': float(angle_errors.max()),
        'minimum_height_mm': float(points[:, 1].min()), 'maximum_height_mm': float(points[:, 1].max()),
        'tolerance_mm': tolerance_mm,
        'minimum_analytic_angular_speed_deg_per_fraction': float(min(abs(twist_rate_deg(value, settings)) for value in [0, 1]))}
    report['passed'] = bool(errors.max() <= tolerance_mm and report['minimum_analytic_angular_speed_deg_per_fraction'] > 0)
    return report
