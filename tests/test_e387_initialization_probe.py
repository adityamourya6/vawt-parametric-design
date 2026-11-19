import json
from pathlib import Path
import tempfile
import unittest
from aero.e387_initialization_probe import SOURCE, configuration
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options


class InitializationProbeTests(unittest.TestCase):
    def test_initialization_is_only_paired_option_change(self):
        text = (SOURCE/'case.cfg').read_text(); before = options(SOURCE/'case.cfg')
        pair = []
        with tempfile.TemporaryDirectory() as d:
            for warm in [False, True]:
                p = Path(d)/'input.cfg'; p.write_text(configuration(text, warm)); after = options(p); pair.append(after)
                self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},
                                 {'ITER','OUTPUT_WRT_FREQ'} | (set() if warm else {'RESTART_SOL'}))
                self.assertEqual(after['ITER'],'3'); self.assertEqual(after['CFL_NUMBER'],'20.0')
            self.assertEqual({k for k in pair[0].keys()|pair[1].keys() if pair[0].get(k)!=pair[1].get(k)}, {'RESTART_SOL'})
        with self.assertRaises(ValueError): configuration(text+'\nRESTART_SOL= NO\n',False)

    def test_archived_decisions_and_initial_states(self):
        root = Path('output/e387_initialization_probe/20261118/fresh_warm3')
        r = json.loads((root/'analysis.json').read_text()); spec = json.loads((root/'experiment.json').read_text())
        self.assertFalse((root/'fresh/restart_input.dat').exists())
        self.assertEqual(binary_hash(root/'warm/restart_input.dat'), spec['source_sha256']['restart_flow.dat'])
        for label, c in r['cases'].items():
            rows = read_history(root/label/'history.csv')
            if c['numerically_feasible']:
                self.assertEqual(len(rows),3); self.assertTrue(c['consecutive'])
                self.assertFalse(any(c['linear_target_misses'].values()))
                self.assertTrue(all(c['state']['state_sign_checks'].values()))
                self.assertTrue(all(c['base_equals_final_numbered'].values()))
            self.assertFalse(c['history_screen']['steady_history_screen_passed'])
            self.assertFalse(c['history_screen']['physical_validation']); self.assertIsNone(c['qualified_coefficients'])
        self.assertTrue(all(r['source_preserved'].values()))
        self.assertFalse(r['candidate_promoted']); self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']); self.assertIsNone(r['qualified_coefficients'])
