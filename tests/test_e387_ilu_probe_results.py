import json
from pathlib import Path
import unittest
from aero.e387_ilu_probe import SOURCE,assess_candidate
from aero.su2_backend import binary_hash,read_history

ROOT=Path('output/e387_ilu_probe/20261118/matched10')


class ILUArchiveTests(unittest.TestCase):
    def test_common_state_and_honest_feasibility(self):
        r=json.loads((ROOT/'analysis.json').read_text());spec=json.loads((ROOT/'experiment.json').read_text())
        for n,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/n),sha)
        for label,c in r['cases'].items():
            self.assertEqual(binary_hash(ROOT/label/'restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
            rows=read_history(ROOT/label/'history.csv')
            if c['feasible']:
                self.assertEqual([v['Inner_Iter'] for v in rows],list(range(10)))
                self.assertFalse(any(c['linear_target_misses'].values()))
                self.assertTrue(all(c['state']['state_sign_checks'].values()))
                self.assertTrue(all(c['base_equals_numbered'].values()))
                self.assertEqual(c['state']['completed_lineage_updates'],311)
                self.assertEqual(binary_hash(ROOT/label/c['state']['restart_file']),c['state']['restart']['sha256'])
            self.assertFalse(c['history_screen']['steady_history_screen_passed'])
            self.assertFalse(c['history_screen']['physical_validation'])
        self.assertTrue(all(r['protected'].values()))
        self.assertFalse(r['production_setting_promoted']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])

    def test_registered_decision_matches_retained_metrics(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        if r['comparison']:
            c=r['comparison'];wall=c['paired_wall']['fields']
            expected=assess_candidate(r['cases']['lu_sgs'],r['cases']['ilu0'],
                                      max(c['history_force_max_absolute_differences'].values()),
                                      max(c['native_field_relative_l2_differences'].values()),
                                      max(wall[k]['relative_l2_change'] for k in ['Pressure_Coefficient','Skin_Friction_Coefficient']))
            self.assertEqual(r['decision'],expected)
        else:self.assertFalse(r['decision']['promising_efficiency_candidate'])
