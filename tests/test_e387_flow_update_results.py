import json
from pathlib import Path
import unittest
from aero.e387_flow_update_probe import SOURCE
from aero.su2_backend import binary_hash,read_history

ROOT=Path('output/e387_flow_update_probe/20261118/matched3')


class FlowUpdateArchiveTests(unittest.TestCase):
    def test_sources_common_starts_and_recorded_exactness(self):
        r=json.loads((ROOT/'analysis.json').read_text());spec=json.loads((ROOT/'experiment.json').read_text())
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        for label in ['limit02','limit10']:
            self.assertEqual(binary_hash(ROOT/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
            rows=read_history(ROOT/label/'history.csv');self.assertEqual(len(rows),3)
            self.assertEqual([v['Inner_Iter'] for v in rows],[0,1,2])
            c=r['cases'][label];self.assertFalse(any(c['linear_target_misses'].values()))
            self.assertTrue(all(c['endpoint']['state_sign_checks'].values()))
            self.assertTrue(all(c['base_equals_numbered'].values()))
            self.assertEqual(c['endpoint']['completed_lineage_updates'],1733)
        self.assertEqual(r['histories_exact'],read_history(ROOT/'limit02/history.csv')==read_history(ROOT/'limit10/history.csv'))
        self.assertEqual(r['native_endpoints_exact'],binary_hash(ROOT/'limit02/restart_flow.dat')==binary_hash(ROOT/'limit10/restart_flow.dat'))
        self.assertEqual(r['wall_endpoints_exact'],binary_hash(ROOT/'limit02/surface_flow.vtk')==binary_hash(ROOT/'limit10/surface_flow.vtk'))

    def test_runtime_step_scaling_matched_wall_samples_and_non_promotion(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        for c in r['cases'].values():
            self.assertEqual(c['sst_over_flow_dt_quantiles'],[1.]*5)
            self.assertEqual(c['sst_cfl_quantiles'],[2.]*5)
            self.assertTrue(all(abs(v)<1e-5 for v in c['dt_extrema_relative_difference_from_history'].values()))
            self.assertGreater(c['all_dt_quantiles'][0],0)
            self.assertFalse(c['history_screen']['steady_history_screen_passed'])
        n=r['first_layer_observations'];self.assertEqual(len(n['samples']),6)
        self.assertTrue(all(v==0 for v in n['wall_max_speed'].values()))
        self.assertTrue(all(s['normal_height']>0 for s in n['samples']))
        self.assertFalse(r['candidate_promoted']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])
