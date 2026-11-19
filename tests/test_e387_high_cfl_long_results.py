import json
from pathlib import Path
import unittest
from aero.e387_high_cfl_long import PILOT,INDICES
from aero.su2_backend import binary_hash,read_history

ROOT=Path('output/e387_high_cfl_long/20261119/continuous301')


class HighCFLLongArchiveTests(unittest.TestCase):
    def test_frozen_checkpoint_histories_match_final_continuous_prefixes(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        if r['history_error']:return
        rows=read_history(ROOT/'run/history.csv')
        for path in ROOT.glob('verified_[0-9][0-9][0-9][0-9][0-9][0-9]/verification.json'):
            receipt=json.loads(path.read_text());frozen=path.parent/'history.csv'
            self.assertEqual(binary_hash(frozen),receipt['frozen_history_sha256'])
            count=receipt['state']['local_inner_iter']+1
            self.assertEqual(read_history(frozen),rows[:count])
        pilot=ROOT/'verified_pilot10'
        if pilot.exists():
            receipt=json.loads((pilot/'verification.json').read_text())
            self.assertEqual(binary_hash(pilot/'history.csv'),receipt['history_sha256'])
            self.assertEqual(read_history(pilot/'history.csv'),rows[:10])

    def test_continuous_lineage_replay_and_endpoint_identity(self):
        r=json.loads((ROOT/'analysis.json').read_text());spec=json.loads((ROOT/'experiment.json').read_text())
        self.assertEqual(binary_hash(ROOT/'run/restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
        if not r['history_error']:
            rows=read_history(ROOT/'run/history.csv')
            self.assertEqual([v['Inner_Iter'] for v in rows],list(range(len(rows))))
            if len(rows)>=10:self.assertEqual(rows[:10],read_history(PILOT/'cfl200/history.csv'))
        for s in r['snapshots']:
            self.assertEqual(s['completed_lineage_updates'],301+s['local_inner_iter']+1)
            self.assertEqual(binary_hash(ROOT/'run'/s['restart_file']),s['restart']['sha256'])
            self.assertEqual(binary_hash(ROOT/'run'/s['wall_file']),s['wall_sha256'])
        if r['full_budget_completed']:
            self.assertEqual(r['completed_updates'],301)
            self.assertEqual([s['local_inner_iter'] for s in r['snapshots']],INDICES)
            self.assertTrue(all(r['base_equals_final_numbered'].values()))
        else:self.assertFalse(r['combined_numerical_screen_passed'])
        self.assertTrue(all(r['protected'].values()))

    def test_numerical_screen_and_physical_release_remain_separate(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        self.assertEqual(r['combined_numerical_screen_passed'],r['limited_numerical_checks_passed'] and r['history_screen']['steady_history_screen_passed'])
        if any(r['inner_misses'].values()):self.assertFalse(r['limited_numerical_checks_passed'])
        self.assertFalse(r['candidate_promoted']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['history_screen']['physical_validation']);self.assertFalse(r['actual_design_eligible'])
        self.assertIsNone(r['qualified_coefficients'])
