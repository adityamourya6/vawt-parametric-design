"""Apply the now-defined default envelope without rewriting historical trials."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import load_design
from screen_helical_envelope import classify_radius


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'output/helical_control_trials/step02/envelope_assessment.json')
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError('Preserve previous assessments')
    config = json.loads((ROOT/'designs/helical_envelope_default.json').read_text())
    limit = config['outer_radius_limit_mm']
    if load_design()['outer_radius_limit_mm'] != limit:
        raise ValueError('Design default and envelope definition disagree')
    bounds = json.loads((ROOT/'designs/approved_parameter_bounds.json').read_text())
    if bounds['outer_radius_limit_mm'] != limit:
        raise ValueError('Approved bounds and envelope definition disagree')
    source = json.loads((ROOT/config['source']).read_text())
    if source['conservative_radius_upper_mm'] != limit:
        raise ValueError('Default enclosure source disagrees')
    mapping = json.loads((ROOT/'output/helical_control_trials/step01/run_map.json').read_text())
    rows = []
    for case, run in mapping.items():
        path = ROOT/'output/native_loft_reconstruction'/run/'envelope.json'
        prior = json.loads(path.read_text())
        status = classify_radius(prior['sampled_radius_mm'], prior['conservative_radius_upper_mm'], limit, prior['floating_point_guard_mm'])
        rows.append({'case': case, 'run': run, 'previous_status': prior['status'], 'status': status,
            'sampled_radius_mm': prior['sampled_radius_mm'], 'conservative_radius_upper_mm': prior['conservative_radius_upper_mm'],
            'conservative_clearance_mm': limit-prior['conservative_radius_upper_mm']})
    report = {'outer_radius_limit_mm': limit, 'definition': config, 'rows': rows,
        'inside_count': sum(row['status'] == 'inside_conservative_bound' for row in rows),
        'outside_count': sum(row['status'] == 'outside' for row in rows),
        'scope': 'Radial acceptance only. Historical null-limit design inputs and envelope reports remain unchanged. Native body checks were previously completed; rotor spacing, supports, CFD and physical performance remain outstanding.'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
