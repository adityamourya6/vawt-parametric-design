import json
from pathlib import Path
import unittest
from aero.e387_high_cfl_probe import PILOT
from aero.su2_backend import binary_hash,read_history

ROOT=Path('output/e387_high_cfl_probe/20261119/matched10')


class HighCFLArchiveTests(unittest.TestCase):
    def test_common_source_control_replay_and_saved_state_scope(self):
        r=json.loads((ROOT/'analysis.json').read_text());spec=json.loads((ROOT/'experiment.json').read_text())
        rows=read_history(ROOT/'cfl20/history.csv')
        self.assertEqual(r['control_cap80_history_exact'],rows==read_history(PILOT/'history.csv'))
        for label,c in r['cases'].items():
            self.assertEqual(binary_hash(ROOT/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
            if c['feasible']:
                rows=read_history(ROOT/label/'history.csv')
                self.assertEqual([v['Inner_Iter'] for v in rows],list(range(10)))
                self.assertFalse(any(c['inner_misses'].values()));self.assertTrue(c['fixed_cfl_verified'])
                self.assertTrue(all(c['state']['state_sign_checks'].values()))
                self.assertTrue(all(c['base_equals_numbered'].values()))
                self.assertEqual(c['state']['completed_lineage_updates'],311)
                self.assertEqual(binary_hash(ROOT/label/c['state']['restart_file']),c['state']['restart']['sha256'])
            self.assertFalse(c['history_screen']['steady_history_screen_passed'])
        self.assertTrue(all(r['protected'].values()))

    def test_honest_feasibility_and_non_promotion(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        self.assertEqual(r['candidate_feasible'],all(c['feasible'] for c in r['cases'].values()) and r['control_cap80_history_exact'] and r['initial_dt_scaling_verified'])
        for c in r['cases'].values():
            if any(c['inner_misses'].values()):self.assertFalse(c['feasible'])
        self.assertFalse(r['candidate_promoted']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])
