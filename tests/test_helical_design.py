import copy
import unittest

import numpy as np

from helical_design import connector_targets, derived, load_design, scale_profiles, validate_design
from profile_placement import BASELINE, curve, extract_profiles, place


class HelicalDesignTests(unittest.TestCase):
    def test_new_designs_require_fixed_envelope_but_history_is_readable(self):
        baseline = load_design()
        self.assertAlmostEqual(baseline['outer_radius_limit_mm'], 137.9674914715258)
        baseline['outer_radius_limit_mm'] = None
        validate_design(baseline)  # Historical pending-limit records stay readable.
        with self.assertRaises(ValueError):
            derived(baseline)
        baseline['outer_radius_limit_mm'] = 150.
        with self.assertRaises(ValueError):
            derived(baseline)

    def test_baseline_and_dependent_pitch(self):
        baseline = load_design()
        values = derived(baseline)
        self.assertEqual(values['settings'], BASELINE)
        self.assertEqual(values['helix_pitch_mm'], 1200.)
        baseline['parameters']['total_twist_deg'] = 120.
        values = derived(baseline)
        self.assertEqual(values['helix_pitch_mm'], 1230.)
        self.assertEqual(values['section_heights_mm'], [0., 205., 410.])
        self.assertEqual(values['section_angles_deg'], [195., 135., 75.])

    def test_reject_invalid_or_unimplemented_controls(self):
        mutations = [
            ('height_mm', 411.), ('outer_radius_limit_mm', -1.),
            ('guide_radius_mm', 109.), ('guide_radius_mm', float('nan')),
            ('chord_scale', True), ('blade_count', 3.), ('blade_count', 5),
            ('thickness_ratio_multiplier', 1.21), ('twist_distribution', .41),
        ]
        for key, value in mutations:
            with self.subTest(key=key, value=value):
                design = load_design()
                target = design if key in design else design['parameters']
                target[key] = value
                with self.assertRaises(ValueError):
                    validate_design(design)
        design = load_design(); design['helix_pitch_mm'] = 1200.
        with self.assertRaises(ValueError):
            validate_design(design)

    def test_profile_scale_preserves_curve_shape_and_source(self):
        profiles, _ = extract_profiles()
        original = copy.deepcopy(profiles)
        scaled = scale_profiles(profiles, 1.02)
        for before, after in zip(profiles, scaled):
            for old, new in zip(before['segments'], after['segments']):
                np.testing.assert_allclose(curve(new, 101), curve(old, 101)*1.02, atol=1e-12, rtol=0)
        self.assertEqual(profiles, original)

    def test_connector_mapping_uses_new_radius_twist_and_scale(self):
        settings = dict(BASELINE, guide_radius_mm=126.5, total_twist_deg=120.)
        points = [place([[10., -5.]], s, BASELINE)[0].tolist() for s in [1., .5, 0.]]
        result = connector_targets({'world_points_mm': points}, settings, 1.02)
        expected = [place([[10.2, -5.1]], s, settings)[0] for s in [1., .5, 0.]]
        np.testing.assert_allclose(result, expected, atol=1e-12, rtol=0)


if __name__ == '__main__':
    unittest.main()
