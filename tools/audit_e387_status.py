"""Replay the narrow CFL/report correction from saved solver logs; no CFD."""
import hashlib
import json
from pathlib import Path


def audit():
    root = Path('output/su2_cfl_bounded/20261115')
    evidence = {}
    for name, expected in [('schedule_min1_max40_growth12', 25.393),
                           ('linear_iter10', 39.993)]:
        path = root / name / 'solver.log'
        samples = []
        for line in path.read_text().splitlines():
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if len(cells) != 11:
                continue
            try:
                values = list(map(float, cells))
            except ValueError:
                continue
            samples.append(values)
        point = [s for s in samples if s[0] == 50]
        if len(point) != 1 or abs(point[0][-1] - expected) > 0.001:
            raise ValueError(f'{name}: unexpected update-50 CFL')
        if not samples or any(s[-3] != 2 for s in samples):
            raise ValueError(f'{name}: unexpected sampled transition iterations')
        evidence[name] = {
            'log_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'sample_count': len(samples),
            'update_50_average_cfl': point[0][-1],
            'sampled_transition_iterations': sorted({s[-3] for s in samples}),
        }
    result = {'evidence': evidence, 'status': 'saved_log_correction_verified',
              'scope': 'Displayed samples only; no all-system cap inference',
              'aerodynamic_validated': False, 'new_solver_runs': 0}
    out = root / 'STATUS_REPAIR_VERIFICATION.json'
    out.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
