import json
from pathlib import Path
import unittest
import numpy as np
from helical_profile_diagnostics import cubic_profiles
from profile_placement import curve

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT/'output/helical_failure_audit/20261105'

def read(path):
    return json.loads(path.read_text())

class FailureAuditTests(unittest.TestCase):
    def test_near_identity_and_lower_twist_controls(self):
        rows = read(AUDIT/'near_identity_controls.json')
        self.assertEqual(len(rows), 12)
        for row in rows:
            self.assertTrue(row['native_solid_created'])
            source = read(ROOT/'designs/helical_sweep_20261105'/(row['case']+'.json'))
            out = ROOT/'output/native_loft_reconstruction'/row['run']
            generated = read(out/'inputs.json')
            expected = dict(source['parameters'])
            expected[row['changed_parameter']] = row['new']
            self.assertEqual(generated['design']['parameters'], expected)
            self.assertTrue(generated['force_rational_arcs'])
            self.assertTrue(generated['force_spline_guide'])
            native = read(out/'validation.json')
            self.assertEqual(native['solid']['body_count'], 1)
            self.assertEqual(native['solid']['fault_count'], 0)
            self.assertTrue(native['solid']['rebuild_result'])

    def test_surface_failure_is_before_caps_and_side_sewing(self):
        for batch, count in [('surface1109', 10), ('sides1109', 15)]:
            paths = list((AUDIT/batch).glob('*/*/probe.json'))
            self.assertEqual(len(paths), count)
            for path in paths:
                row = read(path)
                positive = row['case']=='doe1105c01'
                self.assertNotIn('probe_error', row)
                self.assertEqual(row['sheet_body_count'], int(positive))
                self.assertEqual(row['sheet_fault_counts'], [0] if positive else [])
                self.assertIsNone(row['feature_created'])

    def test_selection_location_and_guide_influence_controls(self):
        for batch in ('seams1109', 'influence1109'):
            paths = list((AUDIT/batch).glob('*/*/probe.json'))
            self.assertEqual(len(paths), 15)
            for path in paths:
                row = read(path)
                expected = row['case']=='doe1105c01' or (row['case']=='doe1105c03' and row['mode'] in ('seam1NoGuide','seam2NoGuide'))
                self.assertNotIn('probe_error', row)
                self.assertEqual(row['valid_single_native_solid'], expected)
                if expected:
                    self.assertLess(row['connector_landmark_max_error_mm'], 1e-5)

    def test_cubic_diagnostic_preserves_sampled_profiles(self):
        profiles = read(ROOT/'output/native_loft_reconstruction/doe1105c03/inputs.json')['profiles']
        converted, checks = cubic_profiles(profiles)
        self.assertEqual(len(checks), 9)
        self.assertLess(max(c['max_representation_error_mm'] for c in checks), 1e-7)
        for old, new in zip(profiles, converted):
            for a, b in zip(old['segments'], new['segments']):
                self.assertTrue(np.all(np.isfinite(curve(b, 1001))))
                np.testing.assert_allclose(curve(a, 2), curve(b, 2), atol=1e-9, rtol=0)

    def test_serial_loft_controls(self):
        for case in ('01','03','04','05','06'):
            paths = list((AUDIT/'serial2'/('doe1105c'+case)).glob('*/probe.json'))
            self.assertEqual(len(paths), 6)
            for path in paths:
                row = read(path)
                self.assertEqual(row['valid_single_native_solid'], case=='01')
                self.assertIn(str(path.parent.name), row['active_path_before_loft'])
                self.assertTrue(row['source_failed_part_sha256'])

    def test_native_profile_regions_are_valid(self):
        rows = read(AUDIT/'extrusions/summary.json')
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertTrue(row['rebuild_success'])
            self.assertEqual(row['solid_body_count'], 3)
            self.assertEqual(row['fault_counts'], [0,0,0])
            self.assertTrue(all(p['feature_created'] and p['closed']==[True] for p in row['profiles']))

    def test_parameter_controls_do_not_claim_recovery(self):
        rows = read(AUDIT/'parameter_controls.json')
        self.assertEqual(len(rows), 8)
        for row in rows:
            expected = row['changed_parameter']=='thickness_ratio_multiplier' or row['source_case'] in ('doe1105c04','doe1105c06')
            self.assertEqual(row['native_solid_created'], expected)
            source = read(ROOT/'designs/helical_sweep_20261105'/(row['source_case']+'.json'))
            generated = read(ROOT/'output/native_loft_reconstruction'/row['run']/'inputs.json')['design']
            expected_parameters = dict(source['parameters'])
            expected_parameters[row['changed_parameter']] = row['new']
            self.assertEqual(generated['parameters'], expected_parameters)

    def test_joined_solids_are_explicitly_unaccepted(self):
        for case in ('03','04'):
            row = read(AUDIT/'joined2'/('doe1105c'+case)/'joined.json')
            self.assertEqual(row['native_solid_count'], 1)
            self.assertEqual(row['fault_count'], 0)
            self.assertLess(row['conservative_radius_upper_mm'], row['outer_radius_limit_mm'])
            self.assertFalse(row['constraint_checks_passed'])
            self.assertGreater(row['max_guide_boundary_error_mm'], 1e-4)

if __name__=='__main__':
    unittest.main()
