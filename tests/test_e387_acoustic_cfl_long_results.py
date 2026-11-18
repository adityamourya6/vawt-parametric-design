import json
from pathlib import Path
import unittest
from aero.e387_acoustic_cfl_long import SOURCE
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options

ROOT=Path('output/e387_acoustic_cfl_long/20261118/matched301')


class AcousticLongArchiveTests(unittest.TestCase):
    def test_common_source_and_only_paired_flow_cfl_change(self):
        spec=json.loads((ROOT/'experiment.json').read_text())
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        for label in ['cfl2','cfl20']:self.assertEqual(binary_hash(ROOT/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
        a,b=options(ROOT/'cfl2/case.cfg'),options(ROOT/'cfl20/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'CFL_NUMBER'})

    def test_honest_completion_checkpoint_identity_and_non_promotion(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        self.assertTrue(all(r['source_preserved'].values()))
        for label,c in r['cases'].items():
            if c['full_budget_completed']:
                rows=read_history(ROOT/label/'history.csv');self.assertEqual(len(rows),301)
                self.assertEqual([v['Inner_Iter'] for v in rows],list(range(301)))
                self.assertTrue(c['pilot10_history_exact'])
                self.assertEqual([s['local_inner_iter'] for s in c['snapshots']],[50,100,150,200,250,300])
                self.assertTrue(all(c['base_equals_final_numbered'].values()))
            else:self.assertFalse(c['combined_numerical_screen_passed'])
            for s in c['snapshots']:
                self.assertEqual(s['completed_lineage_updates'],1733+s['local_inner_iter']+1)
                self.assertEqual(binary_hash(ROOT/label/s['restart_file']),s['restart']['sha256'])
                self.assertEqual(binary_hash(ROOT/label/s['wall_file']),s['wall_sha256'])
            self.assertEqual(c['combined_numerical_screen_passed'],c['limited_numerical_checks_passed'] and c['history_screen']['steady_history_screen_passed'])
            self.assertFalse(c['history_screen']['physical_validation']);self.assertIsNone(c['qualified_coefficients'])
        self.assertFalse(r['candidate_promoted']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])
