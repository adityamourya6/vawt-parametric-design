import json
from pathlib import Path
import unittest
from aero.e387_ilu_repeats import PREVIOUS,ORDERS,timing_decision
from aero.su2_backend import binary_hash,read_history

ROOT=Path('output/e387_ilu_repeats/20261119/alternating3')


class RepeatedTimingArchiveTests(unittest.TestCase):
    def test_all_attempts_share_source_and_reproduce_prior_trajectories(self):
        r=json.loads((ROOT/'analysis.json').read_text());spec=json.loads((ROOT/'experiment.json').read_text())
        self.assertEqual(len(r['pairs']),3);self.assertTrue(all(r['protected'].values()))
        for p in r['pairs']:
            folder=ROOT/f"pair{p['pair']:02d}";detail=json.loads((folder/'analysis.json').read_text())
            execution=json.loads((folder/'execution.json').read_text())
            self.assertEqual([v['label'] for v in execution],ORDERS[p['pair']-1])
            for label,c in detail['cases'].items():
                self.assertEqual(binary_hash(folder/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
                rows=read_history(folder/label/'history.csv')
                self.assertEqual(detail['exact_prior_history_replay'][label],rows==read_history(PREVIOUS/label/'history.csv'))
                if c['feasible']:
                    self.assertEqual(len(rows),10);self.assertFalse(any(c['linear_target_misses'].values()))
                    self.assertTrue(all(c['base_equals_numbered'].values()))
                    self.assertEqual(binary_hash(folder/label/c['state']['restart_file']),c['state']['restart']['sha256'])
                observed=next(v for v in execution if v['label']==label)
                self.assertAlmostEqual(c['seconds'],observed['end_perf_counter']-observed['start_perf_counter'],places=7)
                self.assertFalse(c['history_screen']['steady_history_screen_passed'])
        for n,sha in spec['previous_sha256'].items():self.assertEqual(binary_hash(PREVIOUS/n),sha)

    def test_runtime_rule_does_not_release_physical_or_production_labels(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        self.assertEqual(r['decision'],timing_decision(r['pairs']))
        self.assertFalse(r['production_setting_promoted']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])
