import unittest
from aero.coverage import operating_coverage


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.geometry = {'reference_geometry': {'radius_m': 1.}, 'stations': [{
            'quarter_chord_m': [1.,0.,0.], 'shape': {'chord_m': .1},
            'strip_frame': {'chord': [1.,0.,0.], 'normal': [0.,0.,-1.]}}]}

    def test_zero_induction_analytical_speed_bounds(self):
        row = operating_coverage(self.geometry, winds=(2.,), tsrs=(2.,), rho=1., mu=.01)['records'][0]
        self.assertAlmostEqual(row['omega_rad_s'], 4.)
        self.assertAlmostEqual(row['reynolds_min'], 20.)
        self.assertAlmostEqual(row['reynolds_max'], 60.)
        self.assertEqual(row['undefined_alpha_samples'], 0)

    def test_stationary_section_and_zero_speed(self):
        row = operating_coverage(self.geometry, winds=(2.,), tsrs=(0.,), rho=1., mu=.01)['records'][0]
        self.assertAlmostEqual(row['reynolds_min'], 20.)
        self.assertAlmostEqual(row['reynolds_max'], 20.)
        row = operating_coverage(self.geometry, winds=(2.,), tsrs=(1.,))['records'][0]
        self.assertEqual(row['undefined_alpha_samples'], 1)
        self.assertEqual(row['defined_alpha_samples'], 359)

    def test_invalid_operating_conditions(self):
        for kwargs in [{'winds': (0.,)}, {'mu': -1.}, {'tsrs': (-1.,)}, {'azimuth_count': 2}, {'motion_sign': 0}]:
            with self.assertRaises(ValueError): operating_coverage(self.geometry, **kwargs)

    def test_opposite_motion_changes_signed_omega(self):
        row = operating_coverage(self.geometry, winds=(2.,), tsrs=(2.,), motion_sign=-1, rho=1., mu=.01)['records'][0]
        self.assertEqual(row['omega_rad_s'], -4.)
        self.assertAlmostEqual(row['reynolds_min'], 20.)
        self.assertAlmostEqual(row['reynolds_max'], 60.)
