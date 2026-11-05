"""Run one declared isolated native parameter trial and retain its geometry checks."""
import argparse
import json
from pathlib import Path
import sys

import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import load_design, validate_design
from run_native_loft import build_profiles
from screen_helical_envelope import screen


def run_case(case, radius_limit=None, series='param01'):
    if not series.isalnum():
        raise ValueError('Series must be alphanumeric')
    suite = json.loads((ROOT/'designs/helical_control_trials.json').read_text())
    if case not in suite['cases']:
        raise ValueError('Case must be one of '+', '.join(suite['cases']))
    design = load_design()
    design['name'] = series+case
    design['parameters'].update(suite['cases'][case])
    if radius_limit is not None:
        design['outer_radius_limit_mm'] = radius_limit
    validate_design(design)
    inputs = ROOT/'output/helical_control_trials'/('step01' if series == 'param01' else series)
    inputs.mkdir(parents=True, exist_ok=True)
    path = inputs/f'{case}.json'
    if path.exists():
        raise FileExistsError('Use a new suite to preserve previous trials')
    path.write_text(json.dumps(design, indent=2))
    build_profiles(win32.GetActiveObject('SldWorks.Application'), design['name'], True, path)
    report = screen(design['name'])
    print(json.dumps({'case': case, 'envelope': report['status'],
        'sampled_radius_mm': report['sampled_radius_mm'], 'upper_radius_mm': report['conservative_radius_upper_mm']}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', nargs='+')
    parser.add_argument('--radius-limit-mm', type=float)
    parser.add_argument('--series', default='param01')
    args = parser.parse_args()
    for case in args.case:
        run_case(case, args.radius_limit_mm, args.series)


if __name__ == '__main__':
    main()
