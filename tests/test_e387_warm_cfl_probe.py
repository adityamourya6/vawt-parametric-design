"""Check archived paired provenance and enforce the short-probe release boundary."""
import json
from pathlib import Path
import unittest
from aero.e387_nearwall_audit import SOURCE
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options

ROOT=Path('output/e387_warm_cfl_probe/20261117/matched20')


class WarmCFLProbeTests(unittest.TestCase):
    def test_common_start_and_only_declared_pair_change(self):
        spec=json.loads((ROOT/'experiment.json').read_text())
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        a,b=options(ROOT/'cfl2/case.cfg'),options(ROOT/'cfl5/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'CFL_NUMBER'})
        for label in ['cfl2','cfl5']:
            self.assertEqual(binary_hash(ROOT/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])

    def test_finite_endpoints_have_exact_counter_mapping_and_no_short_probe_release(self):
        report=json.loads((ROOT/'comparison.json').read_text())
        self.assertTrue(all(report['source_preserved'].values()))
        for label,cfl in [('cfl2',2),('cfl5',5)]:
            case=report['cases'][label];rows=read_history(ROOT/label/'history.csv')
            self.assertEqual(case['status'],'batch_completed');self.assertEqual(len(rows),20)
            self.assertEqual([r['Inner_Iter'] for r in rows],list(range(20)))
            self.assertTrue(all(r['Min CFL']==cfl and r['Max CFL']==cfl for r in rows))
            self.assertEqual(case['endpoint']['completed_lineage_updates'],1429)
            self.assertTrue(all(case['endpoint']['state_sign_checks'].values()))
            self.assertTrue(all(case['base_equals_numbered'].values()))
            self.assertFalse(case['history_screen']['steady_history_screen_passed'])
            self.assertIn('Insufficient history',case['history_screen']['reason'])
            self.assertIsNone(case['qualified_coefficients'])
        self.assertFalse(report['candidate_promoted']);self.assertFalse(report['aerodynamic_validated'])
        self.assertFalse(report['actual_design_eligible']);self.assertIsNone(report['qualified_coefficients'])
