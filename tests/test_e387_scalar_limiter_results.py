import json
from pathlib import Path
import unittest
from aero.e387_scalar_limiter_probe import SOURCE
from aero.su2_backend import binary_hash,read_history
from aero.e387_measured_convergence import inspect_restart

ROOT=Path('output/e387_scalar_limiter/20261119/matched10')


class ScalarLimiterArchiveTests(unittest.TestCase):
    def test_completed_comparison_preserves_start_and_native_endpoints(self):
        spec=json.loads((ROOT/'experiment.json').read_text());r=json.loads((ROOT/'analysis.json').read_text())
        self.assertTrue(r['paired_feasibility_passed']);self.assertTrue(r['control_first_record_exact_replay'])
        self.assertEqual(r['paired_config_difference'],['SLOPE_LIMITER_TURB'])
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        for label in ['none','venkat']:
            folder=ROOT/label
            self.assertEqual(binary_hash(folder/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
            metadata=inspect_restart(folder/'restart_flow.dat',175775)
            self.assertEqual(metadata['sha256'],binary_hash(folder/'restart_flow_000009.dat'))
            self.assertEqual(binary_hash(folder/'surface_flow.vtk'),binary_hash(folder/'surface_flow_000009.vtk'))
            rows=read_history(folder/'history.csv');self.assertEqual([v['Inner_Iter'] for v in rows],list(range(10)))
            for row in rows:
                for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']:self.assertLessEqual(row[key],-6)
            self.assertEqual(r['cases'][label]['state']['completed_lineage_updates'],612)

    def test_progress_uses_declared_tail_and_does_not_release_coefficients(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        histories={k:read_history(ROOT/k/'history.csv') for k in ['none','venkat']}
        delta={key:(sum(v[key] for v in histories['venkat'][-3:])-sum(v[key] for v in histories['none'][-3:]))/3
               for key in ['rms[Rho]','rms[LM_1]','rms[LM_2]']}
        for key,value in delta.items():
            self.assertAlmostEqual(value,r['progress']['last_three_mean_log10_rms_candidate_minus_control'][key])
        expected=delta['rms[LM_2]']<=-.20 and delta['rms[LM_1]']<=.05 and delta['rms[Rho]']<=.05
        self.assertEqual(expected,r['progress']['prospective_progress_screen_passed'])
        self.assertIsNone(r['qualified_coefficients']);self.assertFalse(r['candidate_promoted'])
        self.assertFalse(r['aerodynamic_validated']);self.assertFalse(r['actual_design_eligible'])
