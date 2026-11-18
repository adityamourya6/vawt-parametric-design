import json
from pathlib import Path
import unittest
from aero.e387_acoustic_cfl_probe import SOURCE
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options

ROOT=Path('output/e387_acoustic_cfl_probe/20261118/matched10')


class AcousticCFLArchiveTests(unittest.TestCase):
    def test_common_native_starts_sole_pair_change_and_preserved_source(self):
        spec=json.loads((ROOT/'experiment.json').read_text())
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        for label in ['cfl2','cfl20']:self.assertEqual(binary_hash(ROOT/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
        a,b=options(ROOT/'cfl2/case.cfg'),options(ROOT/'cfl20/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'CFL_NUMBER'})

    def test_recorded_feasibility_respects_inner_targets_and_no_physical_promotion(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        for label,c in r['cases'].items():
            if c['batch_status']=='batch_completed':
                self.assertEqual(c['records'],10)
                rows=read_history(ROOT/label/'history.csv');self.assertEqual([v['Inner_Iter'] for v in rows],list(range(10)))
                valid=c['endpoint'] is not None and not any(c['linear_target_misses'].values())
                if c['endpoint'] is not None:
                    valid=valid and all(c['endpoint']['state_sign_checks'].values()) and all(c['base_equals_numbered'].values())
                    self.assertEqual(c['endpoint']['completed_lineage_updates'],1743)
                self.assertEqual(c['numerically_feasible'],valid)
            else:self.assertFalse(c['numerically_feasible'])
            self.assertFalse(c['history_screen']['steady_history_screen_passed'])
            self.assertIsNone(c['qualified_coefficients'])
        if 'initial_dt_candidate_over_control' in r:
            for value in r['initial_dt_candidate_over_control'].values():self.assertAlmostEqual(value,10,places=5)
        self.assertFalse(r['candidate_promoted']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])
