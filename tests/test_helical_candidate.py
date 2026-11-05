import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from verify_helical_candidate import evaluate_candidate


class CandidateGateTests(unittest.TestCase):
    def setUp(self):
        out = ROOT/'output/native_loft_reconstruction/param03coupled'
        self.design = json.loads((out/'inputs.json').read_text())['design']
        self.native = json.loads((out/'validation.json').read_text())
        self.envelope = json.loads((out/'envelope.json').read_text())

    def test_native_and_radial_checks_accept_coupled_trial(self):
        result = evaluate_candidate(self.design, self.native, self.envelope)
        self.assertTrue(result['accepted_native_blade_and_radius'])
        self.assertGreater(result['conservative_clearance_mm'], .15)

    def test_invalid_native_body_is_rejected_even_inside_radius(self):
        self.native['solid']['fault_count'] = 1
        result = evaluate_candidate(self.design, self.native, self.envelope)
        self.assertFalse(result['accepted_native_blade_and_radius'])
        self.assertIn('native_body_invalid', result['failures'])

    def test_valid_solid_outside_radius_is_rejected_even_with_spoofed_status(self):
        self.envelope.update(sampled_radius_mm=138.1, conservative_radius_upper_mm=138.2)
        result = evaluate_candidate(self.design, self.native, self.envelope)
        self.assertFalse(result['accepted_native_blade_and_radius'])
        self.assertIn('envelope_outside', result['failures'])
        self.assertIn('inconsistent_envelope_report', result['failures'])

    def test_unknown_or_mismatched_limit_cannot_pass(self):
        self.envelope['outer_radius_limit_mm'] = None
        result = evaluate_candidate(self.design, self.native, self.envelope)
        self.assertFalse(result['accepted_native_blade_and_radius'])
        self.assertIn('envelope_limit_mismatch', result['failures'])


if __name__ == '__main__':
    unittest.main()
