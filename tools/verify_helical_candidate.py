"""Combine native-body and fixed-envelope checks into an explicit candidate gate."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import validate_design
from screen_helical_envelope import classify_radius


def artifact_sha256(path):
    data = path.read_bytes()
    # Git normalizes these text artifacts on checkout; keep fingerprints stable.
    if path.suffix.lower() in {'.json', '.igs'}:
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def evaluate_candidate(design, native, envelope):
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
    return {'accepted_native_blade_and_radius': not failures, 'failures': failures,
        'outer_radius_limit_mm': limit, 'envelope_status': status,
        'conservative_radius_upper_mm': envelope['conservative_radius_upper_mm'],
        'conservative_clearance_mm': limit-envelope['conservative_radius_upper_mm'],
        'scope': 'Conjunction of recorded native single-blade and conservative radial checks. Does not accept a complete rotor, supports, CFD mesh, physical performance or the full parameter domain.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    args = parser.parse_args()
    if not args.run.isalnum():
        parser.error('Run must be alphanumeric')
    out = ROOT/'output/native_loft_reconstruction'/args.run
    target = out/'candidate_verification.json'
    if target.exists():
        raise FileExistsError('Preserve the existing candidate verification')
    inputs = json.loads((out/'inputs.json').read_text())
    native = json.loads((out/'validation.json').read_text())
    envelope = json.loads((out/'envelope.json').read_text())
    report = evaluate_candidate(inputs['design'], native, envelope)
    report['hash_convention'] = 'JSON/IGES text uses LF-normalized bytes; native CAD uses original binary bytes'
    report['sha256'] = {}
    for name in ['inputs.json', 'validation.json', 'envelope.json', 'reconstructed_blade.SLDPRT', 'reconstructed_blade.igs']:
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
