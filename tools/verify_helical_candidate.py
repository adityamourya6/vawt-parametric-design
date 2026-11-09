"""Combine native-body and fixed-envelope checks into an explicit candidate gate."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import derived, validate_design
from helical_twist import guide_points
from screen_helical_envelope import classify_radius


def artifact_sha256(path):
    data = path.read_bytes()
    # Git normalizes these text artifacts on checkout; keep fingerprints stable.
    if path.suffix.lower() in {'.json', '.igs', '.csv'}:
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def evaluate_candidate(design, native, envelope, thickness_checks=None, guide_checks=None):
    validate_design(design, require_current_envelope=True)
    failures = []
    solid = native['solid']
    if native['status'] != 'native_solid_created' or not solid['rebuild_result']:
        failures.append('native_rebuild_failed')
    if solid['body_count'] != 1 or solid['fault_count'] != 0:
        failures.append('native_body_invalid')
    if not np.isfinite(solid['volume_m3']) or solid['volume_m3'] <= 0:
        failures.append('native_volume_invalid')
    if native['save_errors'] != 0:
        failures.append('native_save_failed')
    if len(native['checks']) != 3 or any(row['segment_count'] != 3 or not np.isfinite(row['spline_max_error_mm']) or row['spline_max_error_mm'] > 1e-7 for row in native['checks']):
        failures.append('profile_check_failed')
    connectors = solid['connector_max_errors_mm']
    if len(connectors) != 3 or not np.all(np.isfinite(connectors)) or max(connectors) > 1e-5:
        failures.append('connector_check_failed')
    guide = solid['guide_anchor_max_error_mm']
    if not np.isfinite(guide) or guide > 1e-4:
        failures.append('guide_check_failed')
    limit = design['outer_radius_limit_mm']
    if native['outer_radius_limit_mm'] != limit or envelope['outer_radius_limit_mm'] != limit:
        failures.append('envelope_limit_mismatch')
    status = classify_radius(envelope['sampled_radius_mm'], envelope['conservative_radius_upper_mm'], limit, envelope['floating_point_guard_mm'])
    if status != 'inside_conservative_bound':
        failures.append('envelope_'+status)
    if status != envelope['status']:
        failures.append('inconsistent_envelope_report')
    multiplier = design['parameters']['thickness_ratio_multiplier']
    thickness_verified = None
    if multiplier != 1 or thickness_checks is not None:
        thickness_verified = bool(thickness_checks is not None and len(thickness_checks) == 3)
        if thickness_verified:
            for row in thickness_checks:
                before, after = row['baseline'], row['deformed']
                values = [before['sampled_chord_mm'], before['sampled_t_over_c'], after['sampled_chord_mm'], after['sampled_t_over_c']]
                thickness_verified = thickness_verified and bool(np.all(np.isfinite(values)))
                thickness_verified = thickness_verified and abs(after['sampled_chord_mm']-design['parameters']['chord_scale']*before['sampled_chord_mm']) <= 1e-7
                thickness_verified = thickness_verified and abs(after['sampled_t_over_c']-multiplier*before['sampled_t_over_c']) <= 1e-8
        if multiplier != 1 and any(row['sample_count'] != 303 for row in native['checks']):
            thickness_verified = False
        if not thickness_verified:
            failures.append('thickness_control_check_failed')
    nonlinear_verified = None
    a = design['parameters']['twist_distribution']
    if a != 0 or guide_checks is not None:
        nonlinear_verified = bool(guide_checks is not None and guide_checks.get('passed') is True and guide_checks.get('sample_count', 0) >= 1001)
        if nonlinear_verified:
            expected = guide_points([1., .5, 0.], derived(design)['settings'])
            declared = np.array(guide_checks['anchor_expected_mm'])
            errors = [guide_checks['max_coordinate_error_mm'], guide_checks['max_anchor_error_mm'], guide_checks['endpoint_position_max_error_mm']]
            nonlinear_verified = bool(np.all(np.isfinite(errors)) and max(errors) <= 1e-4
                and declared.shape == (3, 3) and np.max(np.linalg.norm(declared-expected, axis=1)) <= 1e-7
                and guide_checks['sampled_height_decreases'] and guide_checks['sampled_angle_increases']
                and abs(guide_checks['sampled_top_to_bottom_angle_deg']-design['parameters']['total_twist_deg']) <= 1e-4)
        if not nonlinear_verified:
            failures.append('twist_distribution_check_failed')
    return {'accepted_native_blade_and_radius': not failures, 'failures': failures,
        'input_profile_thickness_verified': thickness_verified,
        'twist_distribution_verified': nonlinear_verified,
        'outer_radius_limit_mm': limit, 'envelope_status': status,
        'conservative_radius_upper_mm': envelope['conservative_radius_upper_mm'],
        'conservative_clearance_mm': limit-envelope['conservative_radius_upper_mm'],
        'scope': 'Conjunction of recorded native single-blade and conservative radial checks. Does not accept a complete rotor, supports, CFD mesh, physical performance or the full parameter domain.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    parser.add_argument('--report-name', default='candidate_verification.json')
    parser.add_argument('--envelope-name', default='envelope.json')
    args = parser.parse_args()
    if not args.run.isalnum():
        parser.error('Run must be alphanumeric')
    out = ROOT/'output/native_loft_reconstruction'/args.run
    if Path(args.report_name).name != args.report_name or Path(args.report_name).suffix != '.json':
        parser.error('Report name must be a JSON filename without directories')
    if Path(args.envelope_name).name != args.envelope_name or Path(args.envelope_name).suffix != '.json':
        parser.error('Envelope name must be a JSON filename without directories')
    target = out/args.report_name
    if target.exists():
        raise FileExistsError('Preserve the existing candidate verification')
    inputs = json.loads((out/'inputs.json').read_text())
    if inputs.get('diagnostic_cubic_profiles'):
        raise ValueError('Diagnostic profile approximations cannot enter production candidate acceptance')
    if inputs.get('section_count', 3) != 3:
        raise ValueError('Experimental intermediate sections require their own finished-body validation gate')
    native = json.loads((out/'validation.json').read_text())
    envelope = json.loads((out/args.envelope_name).read_text())
    thickness_path = out/'thickness_checks.json'
    thickness = json.loads(thickness_path.read_text()) if thickness_path.exists() else None
    guide_path = out/'guide_validation.json'
    guide = json.loads(guide_path.read_text()) if guide_path.exists() else None
    report = evaluate_candidate(inputs['design'], native, envelope, thickness, guide)
    report['hash_convention'] = 'JSON/IGES/CSV text uses LF-normalized bytes; native CAD uses original binary bytes'
    report['sha256'] = {}
    names = ['inputs.json', 'validation.json', args.envelope_name, 'reconstructed_blade.SLDPRT', 'reconstructed_blade.igs']
    if thickness is not None:
        names.append('thickness_checks.json')
    if guide is not None:
        names.extend(['guide_validation.json', 'guide_samples.csv'])
        if (out/'guide_native_bulk.csv').exists():
            names.append('guide_native_bulk.csv')
    for name in names:
        path = out/name
        if not path.is_file():
            raise FileNotFoundError(path)
        report['sha256'][name] = artifact_sha256(path)
    target.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if not report['accepted_native_blade_and_radius']:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
