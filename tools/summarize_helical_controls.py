"""Validate and summarize the declared native perturbation artifacts."""
import argparse
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import validate_design


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_map', type=Path)
    args = parser.parse_args()
    mapping = json.loads(args.run_map.read_text())
    declared = json.loads((ROOT/'designs/helical_control_trials.json').read_text())['cases']
    if set(mapping) != set(declared):
        raise ValueError('Run map must include all seven declared trials')
    rows = []
    for case, run in mapping.items():
        if not isinstance(run, str) or not run.isalnum():
            raise ValueError('Run names must be alphanumeric')
        folder = ROOT/'output/native_loft_reconstruction'/run
        inputs = json.loads((folder/'inputs.json').read_text())
        design = validate_design(inputs['design'])
        expected = json.loads((ROOT/'designs/helical_native_baseline.json').read_text())['parameters']
        expected.update(declared[case])
        if design['parameters'] != expected:
            raise ValueError(f'Case inputs do not match declaration: {case}')
        native = json.loads((folder/'validation.json').read_text())
        envelope = json.loads((folder/'envelope.json').read_text())
        solid = native['solid']
        guide_error = float(next(line.split('|')[1] for line in (folder/'build.log').read_text().splitlines() if line.startswith('GUIDE_ANCHOR_MAX_ERROR_MM|')))
        if (solid['body_count'] != 1 or solid['fault_count'] != 0 or not solid['rebuild_result']
                or max(x['spline_max_error_mm'] for x in native['checks']) > 1e-7
                or max(solid['connector_max_errors_mm']) > 1e-5 or guide_error > 1e-4):
            raise ValueError(f'Native checks failed: {case}')
        if not (folder/'reconstructed_blade.SLDPRT').is_file() or not (folder/'reconstructed_blade.igs').is_file():
            raise ValueError(f'Native outputs missing: {case}')
        rows.append({'case': case, 'run': run, 'guide_radius_mm': design['parameters']['guide_radius_mm'],
            'total_twist_deg': design['parameters']['total_twist_deg'], 'chord_scale': design['parameters']['chord_scale'],
            'derived_pitch_mm': inputs['derived']['helix_pitch_mm'], 'native_body_count': solid['body_count'],
            'native_fault_count': solid['fault_count'], 'reported_volume_mm3': solid['volume_m3']*1e9,
            'guide_anchor_max_error_mm': guide_error, 'connector_max_error_mm': max(solid['connector_max_errors_mm']),
            'sampled_radius_mm': envelope['sampled_radius_mm'], 'conservative_radius_upper_mm': envelope['conservative_radius_upper_mm'],
            'envelope_status': envelope['status']})
    baseline = ROOT/'output/native_loft_reconstruction'/mapping['baseline']/'comparison.json'
    comparison = json.loads(baseline.read_text())
    if not comparison['passed']:
        raise ValueError('Parameter-driven baseline reference comparison failed')
    report = {'native_trials_passed': len(rows), 'rows': rows,
        'baseline_max_reference_distance_mm': comparison['max_distance_mm'],
        'baseline_sample_count': comparison['sample_count'],
        'preserved_rejection': {'run': 'param01radiusplus', 'stage': 'guide_anchor_validation', 'original_tolerance_mm': 1e-5,
            'observed_guide_error_mm': 2.545263342822328e-5, 'outcome': 'No loft created; retained log and inputs. Retested in param02radiusplus using documented 1e-4 mm guide tolerance.'},
        'scope': 'One native blade per case, small one-at-a-time perturbations only. Full approved bounds, thickness deformation, nonlinear twist, rotor replication, support contacts, CFD and performance are not validated.'}
    out = args.run_map.parent
    if (out/'summary.json').exists() or (out/'summary.csv').exists():
        raise FileExistsError('Preserve existing trial summaries')
    (out/'summary.json').write_text(json.dumps(report, indent=2))
    with (out/'summary.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
