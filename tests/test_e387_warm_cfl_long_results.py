"""Verify archived continuous-run provenance independently of aerodynamic outcome."""
import json
from pathlib import Path
import unittest
from aero.e387_nearwall_audit import SOURCE
from aero.su2_backend import binary_hash,read_history

ROOT=Path('output/e387_warm_cfl_long/20261118/recovered301')


class LongCFLArchiveTests(unittest.TestCase):
    def test_shared_start_and_preserved_reference(self):
        spec=json.loads((ROOT/'experiment.json').read_text())
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        for label in ['cfl2','cfl5']:
            self.assertEqual(binary_hash(ROOT/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])

    def test_continuous_checkpoints_and_full_history_without_physical_release(self):
        report=json.loads((ROOT/'comparison.json').read_text())
        self.assertTrue(all(report['source_preserved'].values()))
        for replay in report['interrupted_history_replay'].values():
            self.assertTrue(replay['all_records_exact']);self.assertEqual(replay['available_records'],replay['expected_records'])
        for label,cfl in [('cfl2',2),('cfl5',5)]:
            case=report['cases'][label];rows=read_history(ROOT/label/'history.csv')
            self.assertTrue(case['full_budget_completed']);self.assertEqual(len(rows),301)
            self.assertEqual([r['Inner_Iter'] for r in rows],list(range(301)))
            self.assertTrue(all(r['Min CFL']==cfl and r['Max CFL']==cfl for r in rows))
            self.assertTrue(case['pilot20_history_exact']);self.assertFalse(case['snapshot_errors'])
            self.assertEqual([s['completed_branch_updates'] for s in case['snapshots']],[101,201,301])
            self.assertEqual([s['completed_lineage_updates'] for s in case['snapshots']],[1510,1610,1710])
            for state in case['snapshots']:
                self.assertTrue(all(state['state_sign_checks'].values()))
                self.assertEqual(binary_hash(ROOT/label/state['restart_file']),state['restart']['sha256'])
                self.assertEqual(binary_hash(ROOT/label/state['wall_file']),state['wall_sha256'])
            self.assertTrue(all(case['base_equals_final_numbered'].values()))
            self.assertEqual(set(case['wall_intervals']),{'101_to_201','201_to_301'})
            self.assertEqual(case['history_screen']['policy']['window'],100)
            self.assertEqual(case['history_screen']['policy']['required_windows'],3)
            self.assertFalse(case['history_screen']['physical_validation'])
            self.assertIsNone(case['qualified_coefficients'])
        self.assertFalse(report['candidate_promoted']);self.assertFalse(report['aerodynamic_validated'])
        self.assertFalse(report['actual_design_eligible']);self.assertIsNone(report['qualified_coefficients'])
