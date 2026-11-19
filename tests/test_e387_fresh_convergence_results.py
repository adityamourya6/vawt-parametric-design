import json
from pathlib import Path
import unittest
from aero.e387_fresh_convergence import PILOT, INDICES
from aero.su2_backend import binary_hash, read_history

ROOT = Path('output/e387_fresh_convergence/20261118/continuous301')


class FreshConvergenceResultsTests(unittest.TestCase):
    def test_initialization_history_and_saved_state_provenance(self):
        r=json.loads((ROOT/'analysis.json').read_text()); rows=read_history(ROOT/'run/history.csv')
        self.assertFalse((ROOT/'run/restart_input.dat').exists())
        batch=json.loads((ROOT/'run/run.json').read_text())
        self.assertIsNone(batch['restart']); self.assertEqual(batch['iteration_offset'],0)
        if len(rows)>=3: self.assertEqual(rows[:3], read_history(PILOT/'fresh/history.csv'))
        self.assertEqual([v['Inner_Iter'] for v in rows],list(range(len(rows))))
        for state in r['snapshots']:
            self.assertEqual(state['completed_lineage_updates'],state['local_inner_iter']+1)
            self.assertEqual(binary_hash(ROOT/'run'/state['restart_file']),state['restart']['sha256'])
            self.assertEqual(binary_hash(ROOT/'run'/state['wall_file']),state['wall_sha256'])
        if r['full_budget_completed']:
            self.assertEqual(len(rows),301)
            self.assertEqual([s['local_inner_iter'] for s in r['snapshots']],INDICES)
            self.assertTrue(all(r['base_equals_final_numbered'].values()))
        else: self.assertFalse(r['combined_numerical_screen_passed'])
        self.assertTrue(all(r['protected'].values()))

    def test_numerical_screen_does_not_release_physical_labels(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        self.assertEqual(r['combined_numerical_screen_passed'],r['limited_numerical_checks_passed'] and r['history_screen']['steady_history_screen_passed'])
        if any(r['linear_target_misses'].values()):self.assertFalse(r['limited_numerical_checks_passed'])
        self.assertFalse(r['history_screen']['physical_validation'])
        self.assertFalse(r['aerodynamic_validated']); self.assertFalse(r['candidate_promoted'])
        self.assertFalse(r['actual_design_eligible']); self.assertIsNone(r['qualified_coefficients'])
