"""Validated inputs for the first native helical-blade parameter experiments.

Radius, total twist/distribution, section scale and chord-normal thickness vary. The
approved six-variable exploration bounds remain separate from CAD feasibility.
"""
import copy
import json
import math
from pathlib import Path

import numpy as np

from profile_placement import BASELINE, frame, place, twist_angle_deg, twist_rate_deg

ROOT = Path(__file__).resolve().parent
DEFAULT_DESIGN = ROOT / 'designs/helical_native_baseline.json'


def load_design(path=None):
    data = json.loads(Path(path or DEFAULT_DESIGN).read_text(encoding='utf-8'))
    validate_design(data, require_current_envelope=True)
    return data


def number(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{label} must be a finite number')
    return float(value)


def validate_design(data, require_current_envelope=False):
    expected = {'schema_version', 'name', 'height_mm', 'top_global_angle_deg', 'outer_radius_limit_mm', 'parameters'}
    if not isinstance(data, dict) or set(data) != expected:
        raise ValueError(f'Expected exactly these design fields: {sorted(expected)}')
    if type(data['schema_version']) is not int or data['schema_version'] != 1:
        raise ValueError('Unsupported schema_version')
    if not isinstance(data['name'], str) or not data['name'].strip():
        raise ValueError('Design name must be nonempty text')
    if number(data['height_mm'], 'height_mm') != 410.:
        raise ValueError('Height is fixed at 410 mm')
    if number(data['top_global_angle_deg'], 'top_global_angle_deg') != 75.:
        raise ValueError('Upper reference phase is fixed at 75 degrees')
    limit = data['outer_radius_limit_mm']
    if limit is not None and number(limit, 'outer_radius_limit_mm') <= 0:
        raise ValueError('Outer radius limit must be positive or null (pending)')
    approval = json.loads((ROOT / 'designs/approved_parameter_bounds.json').read_text())
    if require_current_envelope and limit != approval['outer_radius_limit_mm']:
        raise ValueError('New native designs must use the fixed default outer radius limit')
    approved = approval['parameters']
    params = data['parameters']
    if not isinstance(params, dict) or set(params) != set(approved):
        raise ValueError('Parameter fields must match the approved six-variable definitions')
    for key, spec in approved.items():
        value = number(params[key], key)
        if 'allowed' in spec:
            if type(params[key]) is not int or value not in spec['allowed']:
                raise ValueError(f'{key} must be one of {spec["allowed"]}')
        elif not spec['bounds'][0] <= value <= spec['bounds'][1]:
            raise ValueError(f'{key} is outside approved preliminary bounds')
    for key in ['blade_count']:
        if params[key] != approved[key]['baseline']:
            raise ValueError(f'{key} variation is not implemented in this native-blade stage')
    return data


def derived(data):
    validate_design(data, require_current_envelope=True)
    params = data['parameters']
    settings = dict(BASELINE, height_mm=float(data['height_mm']),
        top_global_angle_deg=float(data['top_global_angle_deg']),
        guide_radius_mm=float(params['guide_radius_mm']), total_twist_deg=float(params['total_twist_deg']))
    a = float(params['twist_distribution'])
    if a != 0:
        settings['twist_distribution'] = a
    mean_pitch = 360*settings['height_mm']/settings['total_twist_deg']
    return {'settings': settings, 'helix_pitch_mm': mean_pitch if a == 0 else None,
        'mean_pitch_mm': mean_pitch, 'twist_distribution': a,
        'local_pitch_magnitudes_mm': [float(360*settings['height_mm']/abs(twist_rate_deg(s, settings))) for s in [0., .5, 1.]],
        'guide_angle_law': 'theta_top + Phi*(1-s-a*s*(1-s)); signed proposal twist = -Phi',
        'helix_revolutions': settings['total_twist_deg']/360.,
        'section_heights_mm': [0., .5*settings['height_mm'], settings['height_mm']],
        'section_angles_deg': [float(twist_angle_deg(s, settings)) for s in [0., .5, 1.]],
        'blade_spacing_deg': 360/params['blade_count'],
        'chord_scale': float(params['chord_scale']),
        'thickness_ratio_multiplier': float(params['thickness_ratio_multiplier']),
        'thickness_mapping': 'q_new = chord_scale * (q_chord + k_t*q_normal), about each fixed baseline chord through the sharp anchor. Scales camber relative to that chord line; k_t acts on input-sketch t/c, not every finished-loft slice.',
        'scope': 'One isolated blade; no replicated rotor or regenerated supports'}


def scale_profiles(profiles, scale):
    result = copy.deepcopy(profiles)
    for profile in result:
        for segment in profile['segments']:
            if segment['type'] == 'arc':
                segment['centre_mm'] = (np.array(segment['centre_mm'])*scale).tolist()
                segment['radius_mm'] *= scale
            else:
                segment['control_points_mm'] = (np.array(segment['control_points_mm'])*scale).tolist()
    return result


def connector_targets(chain, settings, scale, thickness_multiplier=1.):
    """Transform recovered baseline landmarks with the same section mapping."""
    result = []
    for point, s in zip(chain['world_points_mm'], [1., .5, 0.]):
        anchor, radial, tangent = frame(s, BASELINE)
        delta = np.array(point)-anchor
        local = np.array([delta@radial, delta@tangent])
        if thickness_multiplier != 1:
            from helical_thickness import chord_frame, map_points
            from profile_placement import extract_profiles
            profile = next(p for p in extract_profiles()[0] if p['height_fraction'] == s)
            local = map_points(local, chord_frame(profile)['axis'], scale, thickness_multiplier)
        else:
            local *= scale
        result.append(place([local], s, settings)[0].tolist())
    return result
