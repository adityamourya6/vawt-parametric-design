import json
from pathlib import Path
import unittest
from aero.momentum import MODEL,CONTINUOUS_MODEL,actuator_state
from aero.dms import solve_induction


class ContinuousMomentumTests(unittest.TestCase):
    def test_continuity_and_explicit_uncorrected_flag(self):
        left=actuator_state(.7-1e-9,CONTINUOUS_MODEL)
        right=actuator_state(.7+1e-9,CONTINUOUS_MODEL)
        self.assertLess(abs(left['thrust_coefficient']-right['thrust_coefficient']),1e-8)
        self.assertTrue(right['uncorrected_high_induction'])
        self.assertFalse(left['uncorrected_high_induction'])
        self.assertEqual(actuator_state(.8)['model'],MODEL)
        self.assertNotEqual(actuator_state(.8)['thrust_coefficient'],actuator_state(.8,CONTINUOUS_MODEL)['thrust_coefficient'])
        with self.assertRaises(ValueError):actuator_state(.2,'unknown closure')
        with self.assertRaises(ValueError):solve_induction(lambda a:0,closure_model='unknown closure')

    def test_continuous_manufactured_root(self):
        target=.72;ct=actuator_state(target,CONTINUOUS_MODEL)['thrust_coefficient']
        result=solve_induction(lambda a:ct,closure_model=CONTINUOUS_MODEL)
        self.assertEqual(result['status'],'converged')
        self.assertAlmostEqual(result['induction'],target,places=8)
        self.assertLess(abs(result['residual']),1e-8)

    def test_matched_archived_experiment_is_not_promoted(self):
        root=Path('output/aero_continuous_closure/20261111/controlled')
        data=json.loads((root/'comparison.json').read_text())
        self.assertTrue(data['default_closure_unchanged'])
        self.assertEqual(len(data['frozen_cells']),3)
        for row in data['frozen_cells']:
            self.assertEqual(row['piecewise']['status'],'no_root')
            self.assertEqual(row['continuous']['status'],'converged')
            self.assertLess(abs(row['continuous']['residual']),1e-8)
        self.assertTrue(all(row['cp'] is None for row in data['continuous']))
        for row in data['continuous']:
            r=json.loads((root/'continuous'/(row['case']+'.json')).read_text())
            reference=json.loads((root/'piecewise'/(row['case']+'.json')).read_text())
            self.assertEqual(r['inputs'],reference['inputs'])
            for key in ['streamtubes','loading_factor','a_max']:
                self.assertEqual(r[key],reference[key])
            self.assertNotEqual(r['closure'],reference['closure'])
            self.assertFalse(r['actual_design_eligible'])
            self.assertFalse(r['aerodynamic_validated'])
