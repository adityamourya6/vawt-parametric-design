import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from screen_helical_envelope import classify_radius, radial_upper, sampled_radius, screen


class EnvelopeBoundTests(unittest.TestCase):
    def quarter_cylinder(self):
        return {'degree_u': 2, 'degree_v': 1, 'knots_u': [0, 0, 0, 1, 1, 1],
            'knots_v': [0, 0, 1, 1], 'parameter_bounds': [0, 1, 0, 1],
            'weights': [[1, 1], [math.sqrt(.5), math.sqrt(.5)], [1, 1]],
            'control_points_mm': [[[1, 0, 0], [1, 2, 0]],
                                  [[1, 0, 1], [1, 2, 1]],
                                  [[0, 0, 1], [0, 2, 1]]]}

    def test_positive_rational_bound_on_exact_unit_cylinder(self):
        spec = self.quarter_cylinder()
        history = radial_upper(spec)
        self.assertAlmostEqual(sampled_radius(spec, 51), 1., places=12)
        self.assertTrue(all(bound >= 1.-1e-12 for bound in history))
        self.assertTrue(all(new <= old+1e-12 for old, new in zip(history, history[1:])))
        self.assertLess(history[-1], 1.01)

    def test_reject_unbounded_assumptions(self):
        spec = self.quarter_cylinder(); spec['weights'][1][0] = -1.
        with self.assertRaises(ValueError):
            radial_upper(spec)
        spec = self.quarter_cylinder(); spec['parameter_bounds'][0] = .1
        with self.assertRaises(ValueError):
            radial_upper(spec)

    def test_extra_refinement_can_resolve_a_fixed_limit_without_geometry_change(self):
        spec = self.quarter_cylinder()
        history = radial_upper(spec, 5)
        limit = (history[3]+history[4])/2+1e-7
        self.assertEqual(classify_radius(1., history[3]+1e-7, limit), 'inconclusive')
        self.assertEqual(classify_radius(1., history[4]+1e-7, limit), 'inside_conservative_bound')
        self.assertGreaterEqual(history[5], 1.-1e-12)
        self.assertLessEqual(history[5], history[4]+1e-12)
        self.assertAlmostEqual(sampled_radius(spec, 51), 1., places=12)
        for invalid in [2, 6, True, 4.]:
            with self.assertRaises(ValueError):
                screen('unused', min_refinements=invalid)

    def test_gate_requires_upper_bound_for_acceptance(self):
        self.assertEqual(classify_radius(137.95, 137.97, None), 'pending_limit')
        self.assertEqual(classify_radius(137.95, 137.97, 138.), 'inside_conservative_bound')
        self.assertEqual(classify_radius(137.95, 137.97, 137.9), 'outside')
        self.assertEqual(classify_radius(137.95, 137.97, 137.96), 'inconclusive')
        with self.assertRaises(ValueError):
            classify_radius(138., 137., 140.)


if __name__ == '__main__':
    unittest.main()
