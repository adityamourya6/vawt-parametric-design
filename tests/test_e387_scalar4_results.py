import json
from pathlib import Path
import unittest
from aero.e387_scalar4_probe import SOURCE
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options

ROOT=Path('output/e387_scalar4_probe/20261118/matched20')


class ScalarProbeArchiveTests(unittest.TestCase):
    def test_initial_states_configuration_pair_and_reference_are_preserved(self):
        spec=json.loads((ROOT/'experiment.json').read_text())
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        for label in ['r1','r4']:
            self.assertEqual(binary_hash(ROOT/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
        a,b=options(ROOT/'r1/case.cfg'),options(ROOT/'r4/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'CFL_REDUCTION_TURB'})

    def test_control_replay_endpoint_mapping_and_no_short_probe_release(self):
        r=json.loads((ROOT/'comparison.json').read_text())
        self.assertTrue(r['control_one_update_exact']);self.assertTrue(all(r['source_preserved'].values()))
        for label,c in r['cases'].items():
            self.assertEqual(c['status'],'batch_completed')
            rows=read_history(ROOT/label/'history.csv');self.assertEqual(len(rows),20)
            self.assertEqual([v['Inner_Iter'] for v in rows],list(range(20)))
            self.assertTrue(all(v['Min CFL']==2 and v['Max CFL']==2 for v in rows))
            self.assertFalse(any(c['linear_target_misses'].values()))
            self.assertTrue(all(c['endpoint']['state_sign_checks'].values()))
            self.assertEqual(c['endpoint']['completed_lineage_updates'],1730)
            self.assertTrue(all(c['base_equals_numbered'].values()))
            self.assertFalse(c['history_screen']['steady_history_screen_passed'])
            self.assertIn('Insufficient history',c['history_screen']['reason'])
            self.assertIsNone(c['qualified_coefficients'])
        self.assertFalse(r['candidate_promoted']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])
