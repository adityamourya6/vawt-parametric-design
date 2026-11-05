"""Summarize native quadratic-guide trials without hiding rejected controls."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify_helical_candidate import evaluate_candidate


def main():
    out = ROOT/'output/helical_control_trials/step05'
    if (out/'summary.json').exists():
        raise FileExistsError('Preserve the existing summary')
    mapping = json.loads((out/'run_map.json').read_text())
    rows = []
    for case, run in mapping.items():
        folder = ROOT/'output/native_loft_reconstruction'/run
        inputs = json.loads((folder/'inputs.json').read_text())
        guide = json.loads((folder/'guide_validation.json').read_text())
        if not guide['passed']:
            raise RuntimeError('A retained final trial lacks valid guide evidence')
        row = {'case': case, 'run': run, 'parameters': inputs['design']['parameters'],
            'section_angles_deg': inputs['derived']['section_angles_deg'],
            'local_pitch_magnitudes_mm': inputs['derived']['local_pitch_magnitudes_mm'],
            'guide_kind': guide['kind'], 'guide_sample_count': guide['sample_count'],
            'max_guide_error_mm': guide['max_coordinate_error_mm'], 'max_guide_anchor_error_mm': guide['max_anchor_error_mm']}
        if (folder/'failure.json').exists():
            row.update(status='rejected_native_loft', failure=json.loads((folder/'failure.json').read_text()))
        else:
            native = json.loads((folder/'validation.json').read_text())
            envelope = json.loads((folder/'envelope.json').read_text())
            thickness = json.loads((folder/'thickness_checks.json').read_text())
            result = evaluate_candidate(inputs['design'], native, envelope, thickness, guide)
            row.update(status='accepted_native_blade_and_radius' if result['accepted_native_blade_and_radius'] else 'rejected_'+result['envelope_status'],
                candidate=result, native_body_count=native['solid']['body_count'], native_fault_count=native['solid']['fault_count'])
        rows.append(row)
    statuses = {r['case']: r['status'] for r in rows}
    if statuses != {'base': 'accepted_native_blade_and_radius', 'identity': 'accepted_native_blade_and_radius',
        'positive': 'accepted_native_blade_and_radius', 'negative': 'accepted_native_blade_and_radius',
        'low': 'rejected_native_loft', 'high': 'rejected_outside', 'combined': 'accepted_native_blade_and_radius'}:
        raise RuntimeError('Unexpected trial outcomes')
    baseline = json.loads((ROOT/'output/native_loft_reconstruction/twist06base/comparison.json').read_text())
    identity = json.loads((ROOT/'output/native_loft_reconstruction/twist06identity/comparison.json').read_text())
    projection = json.loads((ROOT/'output/native_loft_reconstruction/twist06identity/closest_surface_comparison.json').read_text())
    if not baseline['passed']:
        raise RuntimeError('Normal baseline no longer reproduces the reference')
    report = {'rows': rows, 'normal_baseline_max_reference_distance_mm': baseline['max_distance_mm'],
        'forced_spline_identity_max_corresponding_uv_distance_mm': identity['max_distance_mm'],
        'forced_spline_identity_max_sampled_projection_distance_mm': projection['max_sampled_projection_distance_mm'],
        'identity_strict_reproduction_passed': bool(identity['passed']),
        'scope': 'Nonlinear guide/section/connector implementation with sampled native guide and single-blade radial gates. The alternate guide is not an exact reproduction of the original loft at a=0; that production case retains the original helix. Full-domain feasibility, rotor/support geometry, CFD and physical performance are not validated.'}
    (out/'summary.json').write_text(json.dumps(report, indent=2))
    print(json.dumps({'outcomes': statuses, 'normal_baseline_max_mm': baseline['max_distance_mm'],
        'forced_identity_sampled_projection_max_mm': projection['max_sampled_projection_distance_mm']}, indent=2))


if __name__ == '__main__':
    main()
