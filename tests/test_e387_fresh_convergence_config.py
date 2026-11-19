from pathlib import Path
import unittest
from aero.e387_fresh_convergence import PILOT, configuration, options_text


class FreshConvergenceConfigTests(unittest.TestCase):
    def test_only_budget_and_output_change_from_pilot(self):
        text=(PILOT/'fresh/case.cfg').read_text(); before=options_text(text); after=options_text(configuration(text))
        self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}, {'ITER','OUTPUT_WRT_FREQ'})
        self.assertEqual(after['RESTART_SOL'],'NO'); self.assertEqual(after['ITER'],'301')
        self.assertEqual(after['OUTPUT_WRT_FREQ'],'50'); self.assertEqual(after['CFL_NUMBER'],'20.0')

    def test_reject_warm_or_ambiguous_initialization(self):
        text=(PILOT/'fresh/case.cfg').read_text()
        with self.assertRaises(ValueError): configuration(text.replace('RESTART_SOL= NO','RESTART_SOL= YES'))
        with self.assertRaises(ValueError): configuration(text+'\nRESTART_SOL= NO\n')
        with self.assertRaises(ValueError): configuration(text+'\nOUTPUT_WRT_FREQ= 5\n')
