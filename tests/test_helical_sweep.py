import json
from collections import Counter
from pathlib import Path
import unittest

import numpy as np

from helical_design import load_design

ROOT = Path(__file__).resolve().parents[1]


class SweepDefinitionTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT/'output/helical_sweeps/20261105/manifest.json').read_text())
        self.sampled = [c for c in self.manifest['cases'] if c['kind'] == 'sampled_design']

    def test_eleven_frozen_inputs_include_original_baseline_and_known_control(self):
        self.assertEqual(len(self.manifest['cases']), 11)
        self.assertEqual(len(self.sampled), 10)
        baseline = next(c for c in self.manifest['cases'] if c['kind'] == 'default_baseline')
        self.assertEqual(baseline['parameters'], load_design()['parameters'])
        self.assertEqual(self.sampled[0]['parameters'], load_design(ROOT/'designs/helical_nonlinear_candidate.json')['parameters'])
        for case in self.manifest['cases']:
            self.assertEqual(load_design(ROOT/case['input_file'])['parameters'], case['parameters'])

    def test_all_endpoints_distinct_levels_and_balanced_blade_counts(self):
        bounds = json.loads((ROOT/'designs/approved_parameter_bounds.json').read_text())['parameters']
        for key, spec in bounds.items():
            values = [c['parameters'][key] for c in self.sampled]
            if key == 'blade_count':
                self.assertEqual(Counter(values), {2: 3, 3: 4, 4: 3})
            else:
                self.assertEqual(len(set(values)), 10)
                self.assertEqual([min(values), max(values)], spec['bounds'])

    def test_recorded_space_filling_score_matches_frozen_points(self):
        bounds = json.loads((ROOT/'designs/approved_parameter_bounds.json').read_text())['parameters']
        keys = [key for key in bounds if key != 'blade_count']
        matrix = np.array([[(c['parameters'][k]-bounds[k]['bounds'][0])/(bounds[k]['bounds'][1]-bounds[k]['bounds'][0]) for k in keys] for c in self.sampled])
        distances = np.linalg.norm(matrix[:, None]-matrix[None, :], axis=2)[np.triu_indices(10, 1)]
        self.assertAlmostEqual(distances.min(), self.manifest['min_normalized_continuous_distance'], places=10)
        self.assertAlmostEqual(distances.mean(), self.manifest['mean_normalized_continuous_distance'], places=10)
