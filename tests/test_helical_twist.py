import unittest
from pathlib import Path
import sys

import numpy as np

from helical_design import connector_targets, derived, load_design
from helical_twist import check_guide_samples, equation_expressions, guide_points
from profile_placement import BASELINE, frame, place, twist_angle_deg, twist_rate_deg
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from compare_twist_identity import Surface


class NonlinearTwistTests(unittest.TestCase):
    def test_projection_surface_jacobian_matches_finite_difference(self):
        spec = {'degree_u': 1, 'degree_v': 1, 'knots_u': [0, 0, 1, 1], 'knots_v': [0, 0, 1, 1],
            'parameter_bounds': [0, 1, 0, 1], 'weights': [[1., .7], [1.4, 1.]],
            'control_points_mm': [[[0, 0, 0], [0, 0, 1]], [[1, 0, 0], [1, .2, 1]]]}
        surface = Surface(spec)
        x = np.array([.31, .62]); h = 1e-6
        finite = np.column_stack([(surface.value_jac(x+h*np.eye(2)[i])[0]-surface.value_jac(x-h*np.eye(2)[i])[0])/(2*h) for i in [0, 1]])
        np.testing.assert_allclose(surface.value_jac(x)[1], finite, atol=1e-9, rtol=1e-8)

    def test_zero_is_exact_baseline(self):
        settings = dict(BASELINE, twist_distribution=0.)
        for s in np.linspace(0, 1, 101):
            np.testing.assert_array_equal(frame(s, settings)[0], frame(s, BASELINE)[0])
        self.assertEqual(derived(load_design())['helix_pitch_mm'], 1200.)

    def test_equation_length_literals_use_document_millimetres(self):
        x, y, z = equation_expressions(BASELINE)
        self.assertTrue(x.startswith('127.5*cos('))
        self.assertTrue(z.startswith('127.5*sin('))
        self.assertEqual(y, '410*(1-t)')

    def test_endpoints_total_twist_and_monotonicity(self):
        for a in [-.4, -.1, .1, .4]:
            settings = dict(BASELINE, twist_distribution=a)
            s = np.linspace(0, 1, 1001)
            angles = twist_angle_deg(s, settings)
            self.assertEqual(angles[0], 198.)
            self.assertEqual(angles[-1], 75.)
            self.assertTrue(np.all(np.diff(angles) < 0))
            self.assertTrue(np.all(twist_rate_deg(s, settings) < 0))
            self.assertAlmostEqual(float(twist_angle_deg(.5, settings)), 136.5-30.75*a)

    def test_rate_matches_numerical_angle_derivative(self):
        s = np.linspace(.01, .99, 101); h = 1e-6
        for a in [-.4, 0., .4]:
            settings = dict(BASELINE, twist_distribution=a)
            numerical = (twist_angle_deg(s+h, settings)-twist_angle_deg(s-h, settings))/(2*h)
            np.testing.assert_allclose(twist_rate_deg(s, settings), numerical, atol=3e-8, rtol=1e-8)

    def test_dependent_pitch_is_local_not_constant(self):
        design = load_design(); design['parameters']['twist_distribution'] = .2
        values = derived(design)
        self.assertIsNone(values['helix_pitch_mm'])
        self.assertEqual(values['local_pitch_magnitudes_mm'], [1000., 1200., 1500.])
        self.assertAlmostEqual(values['section_angles_deg'][1], 130.35)

    def test_connector_follows_shifted_middle_frame(self):
        settings = dict(BASELINE, twist_distribution=.2)
        chain = {'world_points_mm': [place([[10., -5.]], s, BASELINE)[0].tolist() for s in [1., .5, 0.]]}
        expected = [place([[10., -5.]], s, settings)[0] for s in [1., .5, 0.]]
        np.testing.assert_allclose(connector_targets(chain, settings, 1.), expected, atol=1e-12, rtol=0)

    def test_dense_guide_gate_rejects_linear_guide_for_nonlinear_design(self):
        settings = dict(BASELINE, twist_distribution=.2)
        s = np.linspace(1, 0, 1001)
        self.assertTrue(check_guide_samples(guide_points(s, settings), settings)['passed'])
        self.assertFalse(check_guide_samples(guide_points(s, BASELINE), settings)['passed'])


if __name__ == '__main__':
    unittest.main()
