import unittest
from unittest.mock import patch
from aero.match_qblade_cells import compare
from aero.momentum import actuator_state, CLASSICAL_BUHL_MODEL
from aero.dms import StraightRotor, straight_dms


class ZeroPolar:
    def lookup(self, alpha, re): return {'cl':0., 'cd':0.}


class CellMatchTests(unittest.TestCase):
    def test_native_kinematics_polars_and_interior_loading(self):
        data,_ = compare()
        self.assertLess(data['max_alpha_error_deg'],5e-6)
        self.assertLess(data['max_relative_speed_error_m_s'],5e-7)
        # Recomputed alpha/W propagate the native seven-digit export rounding.
        self.assertLess(data['max_cl_error'],1e-6)
        self.assertLess(data['max_cd_error'],1e-7)
        self.assertEqual(data['interior_upstream_samples'],34)
        self.assertLess(data['max_interior_arc_buhl_residual'],9e-5)
        self.assertEqual(data['nonpositive_classical_upstream_wakes'],5)
        self.assertFalse(data['benchmark_validation_passed'])

    def test_buhl_join_and_negative_wake_not_hidden(self):
        self.assertAlmostEqual(actuator_state(.4,CLASSICAL_BUHL_MODEL)['thrust_coefficient'],.96)
        self.assertAlmostEqual(actuator_state(.400000001,CLASSICAL_BUHL_MODEL)['thrust_coefficient'],.96,places=7)
        self.assertAlmostEqual(actuator_state(.6,CLASSICAL_BUHL_MODEL)['wake_speed_ratio'],-.2)
        root={'status':'converged','induction':.6,'roots':[.6]}
        with patch('aero.dms.solve_induction',return_value=root):
            result=straight_dms(StraightRotor(.05,.16,.02,3),ZeroPolar(),3.1,2,
                closure_model=CLASSICAL_BUHL_MODEL,loading_area_policy='arc')
        self.assertIsNone(result['metrics'])
        self.assertEqual(result['cells'][0]['wake_status'],'nonpositive_classical_wake')

    def test_default_area_preserved_and_unknown_policy_rejected(self):
        rotor=StraightRotor(.05,.16,.02,3)
        result=straight_dms(rotor,ZeroPolar(),3.1,2)
        self.assertEqual(result['cell_area_policy'],'midpoint_projected_width')
        with self.assertRaises(ValueError):straight_dms(rotor,ZeroPolar(),3.1,2,loading_area_policy='guess')
