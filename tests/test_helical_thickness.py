import unittest

import numpy as np

from helical_thickness import arc_as_nurbs, chord_frame, deform_profiles, deformation_checks, farthest_spline_point, map_points
from profile_placement import curve, extract_profiles


class ThicknessTests(unittest.TestCase):
    def setUp(self):
        self.profiles = extract_profiles()[0]

    def test_rational_arc_is_exact_circle_with_original_endpoints(self):
        for profile in self.profiles:
            for arc in (s for s in profile['segments'] if s['type'] == 'arc'):
                rational = arc_as_nurbs(arc)
                points = curve(rational, 1001)
                np.testing.assert_allclose(np.linalg.norm(points-np.array(arc['centre_mm']), axis=1), arc['radius_mm'], atol=1e-11, rtol=0)
                np.testing.assert_allclose(points[[0, -1]], curve(arc, 2), atol=1e-11, rtol=0)
                self.assertTrue(np.all(np.array(rational['weights']) > 0))

    def test_stationary_search_finds_interior_farthest_point(self):
        segment = {'degree': 3, 'knots': [0, 0, 0, 0, 1, 1, 1, 1],
            'weights': [1]*4, 'control_points_mm': [[0, 0], [2, 0], [2, 0], [0, 0]]}
        np.testing.assert_allclose(farthest_spline_point(segment), [1.5, 0], atol=1e-12)

    def test_baseline_path_is_unchanged(self):
        self.assertEqual(deform_profiles(self.profiles, 1., 1.), self.profiles)

    def test_chord_and_anchor_fixed_with_independent_thickness(self):
        for multiplier in [.8, .98, 1.02, 1.2]:
            changed = deform_profiles(self.profiles, 1., multiplier)
            checks = deformation_checks(self.profiles, changed, 1., multiplier)
            self.assertLess(max(row['chord_error_mm'] for row in checks), 1e-10)
            self.assertLess(max(row['t_over_c_error'] for row in checks), 1e-10)
            for profile in self.profiles:
                frame = chord_frame(profile)
                axis, normal = np.array(frame['axis']), np.array(frame['normal'])
                points = np.vstack([curve(s, 101) for s in profile['segments']])
                mapped = map_points(points, axis, 1., multiplier)
                np.testing.assert_allclose(mapped@axis, points@axis, atol=1e-11, rtol=0)
                np.testing.assert_allclose(mapped@normal, multiplier*(points@normal), atol=1e-11, rtol=0)
                np.testing.assert_array_equal(map_points([[0, 0]], axis, 1., multiplier), [[0, 0]])


if __name__ == '__main__':
    unittest.main()
