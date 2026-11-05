import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from build_helical_rotor import rotation
from helical_design import derived, load_design


class RotorTests(unittest.TestCase):
    def test_allowed_counts_have_equal_spacing_and_same_blade_settings(self):
        design = load_design()
        settings = derived(design)['settings']
        for n in [2, 3, 4]:
            design['parameters']['blade_count'] = n
            values = derived(design)
            self.assertEqual(values['settings'], settings)
            self.assertEqual(values['blade_spacing_deg']*n, 360)

    def test_rotations_preserve_shaft_height_radius_and_orientation(self):
        points = np.array([[125., 0., 0.], [17., 205., -91.], [-20., 410., 110.]])
        for n in [2, 3, 4]:
            for i in range(n):
                angle = 2*np.pi*i/n
                matrix = rotation(angle)
                moved = points @ matrix
                np.testing.assert_allclose(moved[:, 1], points[:, 1], atol=1e-12)
                np.testing.assert_allclose(np.hypot(moved[:, 0], moved[:, 2]), np.hypot(points[:, 0], points[:, 2]), atol=1e-12)
                np.testing.assert_allclose(moved @ rotation(-angle), points, atol=1e-12)
                self.assertAlmostEqual(np.linalg.det(matrix), 1.)
                np.testing.assert_allclose(moved[0], [125*np.cos(angle), 0., 125*np.sin(angle)], atol=1e-12)
