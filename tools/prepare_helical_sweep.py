"""Freeze ten endpoint-inclusive maximin designs plus the default baseline."""
import copy
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import load_design, validate_design

KEYS = ['guide_radius_mm', 'total_twist_deg', 'twist_distribution', 'chord_scale', 'thickness_ratio_multiplier']
SEED = 20261105


def designs():
    bounds = json.loads((ROOT/'designs/approved_parameter_bounds.json').read_text())
    anchor = load_design(ROOT/'designs/helical_nonlinear_candidate.json')
    levels = []
    for key in KEYS:
        low, high = bounds['parameters'][key]['bounds']
        values = np.linspace(low, high, 10)
        nearest = int(np.argmin(abs(values-anchor['parameters'][key])))
        values[nearest] = anchor['parameters'][key]
        levels.append(values)
    rng, best, best_score = np.random.default_rng(SEED), None, None
    low = np.array([bounds['parameters'][key]['bounds'][0] for key in KEYS])
    high = np.array([bounds['parameters'][key]['bounds'][1] for key in KEYS])
    for _ in range(4000):
        matrix = np.array([[anchor['parameters'][key]]+rng.permutation(values[values != anchor['parameters'][key]]).tolist()
                           for key, values in zip(KEYS, levels)]).T
        normalized = (matrix-low)/(high-low)
        distances = np.linalg.norm(normalized[:, None]-normalized[None, :], axis=2)[np.triu_indices(10, 1)]
        score = (float(distances.min()), float(distances.mean()))
        if best_score is None or score > best_score:
            best, best_score = matrix, score
    counts = [3]+rng.permutation([2, 2, 2, 3, 3, 3, 4, 4, 4]).tolist()
    result = []
    for index, (row, count) in enumerate(zip(best, counts), 1):
        design = copy.deepcopy(anchor)
        design['name'] = f'doe1105c{index:02}'
        design['parameters'] = {key: float(round(value, 12)) for key, value in zip(KEYS, row)}
        design['parameters']['blade_count'] = int(count)
        validate_design(design, require_current_envelope=True)
        result.append(design)
    return result, best_score


def main():
    target = ROOT/'designs/helical_sweep_20261105'
    target.mkdir(exist_ok=False)
    out = ROOT/'output/helical_sweeps/20261105'
    out.mkdir(parents=True, exist_ok=False)
    sampled, score = designs()
    baseline = load_design()
    baseline['name'] = 'doe1105base'
    cases = []
    for design in [baseline]+sampled:
        path = target/f"{design['name']}.json"
        path.write_text(json.dumps(design, indent=2))
        cases.append({'run': design['name'], 'kind': 'default_baseline' if design is baseline else 'sampled_design',
                      'input_file': path.relative_to(ROOT).as_posix(), 'parameters': design['parameters']})
    manifest = {'seed': SEED, 'cases': cases,
        'sampling': 'Ten distinct levels per continuous control, including both approved endpoints. One level is anchored to the previously accepted combined candidate. Remaining levels are permuted in 4000 seeded trials to maximize minimum normalized Euclidean distance, then mean distance. Discrete counts balanced 3/4/3 across N=2/3/4.',
        'min_normalized_continuous_distance': score[0], 'mean_normalized_continuous_distance': score[1],
        'evaluation': 'Fresh default baseline and ten sampled inputs. Attempt native blade, conservative envelope, typed candidate gate, blade replication, regenerated supports and sampled joint coverage in order. Stop downstream generation on rejection; retain all failures. Baseline also receives strict sampled comparison with preserved original blade.',
        'scope': 'Geometric design sweep, not optimization, full-domain certification, CFD or physical performance assessment.'}
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2))
    for case in cases:
        print(case['run'], case['parameters'])


if __name__ == '__main__':
    main()
