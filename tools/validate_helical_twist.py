"""Build declared nonlinear twist trials and preserve native/radial outcomes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import load_design
from run_native_loft import build_profiles
from screen_helical_envelope import screen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='+')
    parser.add_argument('--series', default='twist05')
    args = parser.parse_args()
    if not args.series.isalnum():
        parser.error('Series must be alphanumeric')
    suite = json.loads((ROOT/'designs/helical_twist_trials.json').read_text())['cases']
    for case in args.cases:
        if case not in suite:
            parser.error('Unknown nonlinear twist trial')
        spec = suite[case]
        design = load_design(); design['name'] = args.series+case
        design['parameters'].update(spec['parameters'])
        folder = ROOT/'output/helical_control_trials'/('step05' if args.series == 'twist05' else args.series)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder/f'{case}.json'
        if path.exists():
            raise FileExistsError('Use a new series to preserve previous trials')
        path.write_text(json.dumps(design, indent=2))
        try:
            build_profiles(win32.GetActiveObject('SldWorks.Application'), design['name'], True, path,
                force_spline_guide=spec['force_spline_guide'])
        except RuntimeError:
            failure_path = ROOT/'output/native_loft_reconstruction'/design['name']/'failure.json'
            failure = json.loads(failure_path.read_text()) if failure_path.exists() else {}
            if failure.get('stage') not in {'guide_anchor_validation', 'loft_selection', 'create_loft', 'loft_connectors', 'solid_validation'}:
                raise
            print(json.dumps({'case': case, 'status': 'rejected_native', 'failure': failure}), flush=True)
            continue
        radial = screen(design['name'])
        gate = subprocess.run([sys.executable, str(ROOT/'tools/verify_helical_candidate.py'), design['name']], cwd=ROOT)
        if gate.returncode not in [0, 2]:
            raise RuntimeError('Candidate verification could not complete')
        print(json.dumps({'case': case, 'radial_status': radial['status'], 'candidate_gate_exit': gate.returncode}), flush=True)


if __name__ == '__main__':
    main()
