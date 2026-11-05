"""Summarize thickness acceptance and retained native/radial rejection cases."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify_helical_candidate import evaluate_candidate


def main():
    out = ROOT/'output/helical_control_trials/step04'
    if (out/'summary.json').exists():
        raise FileExistsError('Preserve previous summaries')
    rows = []
    for case in ['base', 'thin', 'thick', 'low', 'high', 'identity']:
        folder = ROOT/'output/native_loft_reconstruction'/('thick04'+case)
        inputs = json.loads((folder/'inputs.json').read_text())
        metrics = json.loads((folder/'thickness_checks.json').read_text())
        row = {'case': case, 'run': folder.name, 'parameters': inputs['design']['parameters'],
            'max_chord_error_mm': max(m['chord_error_mm'] for m in metrics),
            'max_t_over_c_error': max(m['t_over_c_error'] for m in metrics),
            'input_profile_metrics': metrics}
        if (folder/'failure.json').exists():
            row.update(status='rejected_native_loft', failure=json.loads((folder/'failure.json').read_text()))
        else:
            native = json.loads((folder/'validation.json').read_text())
            envelope_name = 'envelope_refined.json' if case == 'identity' else 'envelope.json'
            envelope = json.loads((folder/envelope_name).read_text())
            result = evaluate_candidate(inputs['design'], native, envelope, metrics)
            row.update(status='accepted_native_blade_and_radius' if result['accepted_native_blade_and_radius'] else 'rejected_'+result['envelope_status'],
                candidate_result=result, native_body_count=native['solid']['body_count'], native_fault_count=native['solid']['fault_count'],
                native_curve_samples=sum(m['sample_count'] for m in native['checks']),
                max_native_curve_error_mm=max(m['spline_max_error_mm'] for m in native['checks']))
        rows.append(row)
    expected = ['accepted_native_blade_and_radius']*3+['rejected_native_loft', 'rejected_outside', 'accepted_native_blade_and_radius']
    if [row['status'] for row in rows] != expected:
        raise RuntimeError('Unexpected thickness trial outcomes')
    baseline = json.loads((ROOT/'output/native_loft_reconstruction/thick04base/comparison.json').read_text())
    identity = json.loads((ROOT/'output/native_loft_reconstruction/thick04identity/identity_comparison.json').read_text())
    if not baseline['passed'] or not identity['passed']:
        raise RuntimeError('Baseline or rational identity comparison failed')
    report = {'rows': rows, 'baseline_comparison_max_mm': baseline['max_distance_mm'],
        'rational_identity_sampled_max_mm': identity['sampled_max_distance_mm'],
        'rational_identity_sampled_tolerance_mm': identity['sampled_tolerance_mm'],
        'scope': 'Input-sketch thickness control, two small accepted thickness perturbations, two rejected endpoint trials, and a representation control. Does not certify all approved bounds or combinations, finished-loft t/c at every height, camber preservation, rotor/support geometry, CFD or physical performance.'}
    (out/'summary.json').write_text(json.dumps(report, indent=2))
    print(json.dumps({'outcomes': [(row['case'], row['status']) for row in rows],
        'baseline_max_mm': report['baseline_comparison_max_mm'], 'identity_max_mm': report['rational_identity_sampled_max_mm']}, indent=2))


if __name__ == '__main__':
    main()
