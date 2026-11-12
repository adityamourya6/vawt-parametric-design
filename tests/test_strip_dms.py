import copy
import json
from pathlib import Path
import unittest
import numpy as np
from aero.strip_dms import strip_dms
from aero.strip_benchmark import synthetic_geometry
from aero.evaluator import OperatingPoint
from aero.dms import StraightRotor, straight_dms
from aero.polars import PolarUnavailable


class AnalyticPolar:
    def lookup(self,alpha,re):return {'cl':.2*np.sin(2*np.radians(alpha)),'cd':0.}


class MissingPolar:
    def lookup(self,alpha,re):raise PolarUnavailable('Manufactured coverage gap')


class StripTests(unittest.TestCase):
    def test_straight_and_nonlinear_phase_preserve_all_cell_states(self):
        root=Path('output/strip_adapter/20261111')
        reference=json.loads((root/'straight_reference.json').read_text())
        for name in ['straight','nonlinear_phase']:
            result=json.loads((root/f'{name}.json').read_text())['result']
            self.assertAlmostEqual(result['metrics']['cp'],reference['metrics']['cp'],places=12)
            for station in range(3):
                cells=[c for c in result['cells'] if c['station_index']==station]
                np.testing.assert_allclose([c['induction'] for c in cells],
                    [c['induction'] for c in reference['cells']],atol=1e-11)
            self.assertFalse(result['actual_design_eligible'])

    def test_variable_radius_chord_use_global_omega_and_height_weights(self):
        g=synthetic_geometry(radius=.1,height=.16,chord=.002,count=2,phases=(0.,.7))
        g['stations'][0]['quarter_chord_m']=[0,0,.07]
        g['stations'][0]['shape']['chord_m']=.0015
        op=OperatingPoint(3.1,3);p=AnalyticPolar()
        result=strip_dms(g,{'synthetic_naca0021':p},op,1,streamtubes=8)
        self.assertEqual(result['status'],'converged')
        expected=0.
        for station in g['stations']:
            radius=np.hypot(station['quarter_chord_m'][0],station['quarter_chord_m'][2])
            reference=straight_dms(StraightRotor(radius,station['height_integration_weight_m'],station['shape']['chord_m'],2),
                p,3.1,3*radius/.1,mu=1.225*op.kinematic_viscosity_m2_s,streamtubes=8)
            self.assertEqual(reference['status'],'converged')
            expected+=reference['metrics']['mean_torque_about_minus_y_Nm']
        self.assertAlmostEqual(result['metrics']['mean_torque_about_minus_y_Nm'],expected,places=12)
        self.assertAlmostEqual(result['metrics']['signed_omega_rad_s'],93.)

    def test_missing_data_and_bad_radius_do_not_release_partial_power(self):
        g=synthetic_geometry();op=OperatingPoint(3.1,3)
        with self.assertRaises(ValueError):strip_dms(g,{},op,1)
        result=strip_dms(g,{'synthetic_naca0021':MissingPolar()},op,1,streamtubes=4)
        self.assertEqual(result['status'],'incomplete');self.assertIsNone(result['metrics'])
        self.assertEqual(result['cells'][-1]['status'],'polar_unavailable')
        broken=copy.deepcopy(g);broken['stations'][0]['quarter_chord_m']=[0,0,0]
        with self.assertRaises(ValueError):strip_dms(broken,{'synthetic_naca0021':AnalyticPolar()},op,1)
