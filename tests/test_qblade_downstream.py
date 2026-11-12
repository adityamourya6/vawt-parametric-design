import unittest
from aero.qblade_downstream_audit import audit, compatibility_replay


class DownstreamTests(unittest.TestCase):
    def test_frozen_upstream_normalization_and_force_integration(self):
        result=audit()
        self.assertEqual(result['interior_downstream_samples'],29)
        self.assertLess(result['max_interior_loading_residual'],8e-5)
        self.assertLess(result['max_replayed_downstream_disk_error_m_s'],8e-5)
        self.assertLess(abs(result['cp_difference']),2e-8)
        negative=[c for c in result['cells'] if c['paired_inlet_m_s']<0]
        self.assertEqual(len(negative),5)
        for cell in negative:
            self.assertAlmostEqual(cell['native_disk_m_s'],.01,places=7)
            self.assertEqual(cell['replay_disk_m_s'],.01)

    def test_independent_replay_retains_constrained_state_labels(self):
        result=compatibility_replay()
        self.assertEqual(result['status'],'completed_reference_experiment')
        self.assertEqual(len(result['cells']),72)
        self.assertLess(abs(result['cp']-.38910589),2e-5)
        self.assertLess(result['max_native_disk_error_m_s'],4e-4)
        self.assertEqual(result['constrained_cells'],9)
        for cell in result['cells']:
            if cell['status']=='residual_root':self.assertLess(abs(cell['residual']),1e-8)
            else:self.assertIn(cell['induction'],[.01,.99])
        # Positive disk speeds below .01 must not be raised to the floor.
        self.assertTrue(any(0<c['disk_m_s']<.01 for c in result['cells']))
        self.assertFalse(result['benchmark_validation_passed'])
        self.assertFalse(result['actual_design_eligible'])
