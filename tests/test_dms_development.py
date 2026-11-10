import unittest
import json
from pathlib import Path
import numpy as np
from aero.benchmark_polars import NACA0021Fixture
from aero.blade_element import section_load, shaft_torque
from aero.dms import StraightRotor, straight_dms, solve_induction
from aero.momentum import actuator_state
from aero.polars import PolarUnavailable


class ZeroPolar:
    def lookup(self, alpha, re): return {'cl':0.,'cd':0.}


class DMSDevelopmentTests(unittest.TestCase):
    def test_momentum_low_and_high_loading_and_positive_wake(self):
        self.assertEqual(actuator_state(0.)['thrust_coefficient'], 0.)
        self.assertAlmostEqual(actuator_state(.5)['thrust_coefficient'], 10/9)
        self.assertAlmostEqual(actuator_state(.5)['wake_speed_ratio'], 1/3)
        self.assertAlmostEqual(actuator_state(.8)['thrust_coefficient'], .889-(.0203-(.8-.143)**2)/.6427)
        self.assertGreater(actuator_state(.8)['wake_speed_ratio'],0.)
        for a in [-.1,1.1,float('nan')]:
            with self.assertRaises(ValueError): actuator_state(a)

    def test_manufactured_induction_roots_and_missing_polar(self):
        for target in [.2,.8]:
            ct = actuator_state(target)['thrust_coefficient']
            result = solve_induction(lambda a: ct)
            self.assertEqual(result['status'],'converged')
            self.assertAlmostEqual(result['induction'],target,places=7)
        result = solve_induction(lambda a: actuator_state(a)['thrust_coefficient']+(a-.2)*(a-.4))
        self.assertEqual(result['status'],'ambiguous_roots')
        gap = (actuator_state(.7)['thrust_coefficient']+actuator_state(float(np.nextafter(.7,1.)))['thrust_coefficient'])/2
        self.assertEqual(solve_induction(lambda a: gap)['status'],'no_root')
        def missing(a): raise PolarUnavailable('intentionally uncovered')
        self.assertEqual(solve_induction(missing)['status'],'polar_unavailable')

    def test_vector_load_matches_independent_trigonometry(self):
        rho, chord, radius, omega, velocity, cl, cd = 1.2,.1,2.,3.,4.,.7,.04
        for theta in np.r_[-np.linspace(.1,np.pi-.1,19), np.linspace(.1,np.pi-.1,19)]:
            alpha = np.arctan2(velocity*np.sin(theta),omega*radius+velocity*np.cos(theta))
            speed = np.sqrt(velocity**2+2*velocity*omega*radius*np.cos(theta)+(omega*radius)**2)
            r = radius*np.array([-np.sin(theta),0.,np.cos(theta)])
            ec = np.array([np.cos(theta),0.,np.sin(theta)]); en = -r/radius
            w = np.array([velocity,0.,0.])-np.cross([0.,-omega,0.],r)
            load = section_load(w,ec,en,chord,rho,1.8e-5,cl,cd)
            expected_fx = .5*rho*chord*speed**2*(cd*np.cos(theta-alpha)+cl*np.sin(theta-alpha))
            expected_q = .5*rho*chord*speed**2*radius*(cl*np.sin(alpha)-cd*np.cos(alpha))
            self.assertAlmostEqual(load['force_per_span_N_m'][0],expected_fx)
            self.assertAlmostEqual(shaft_torque(load['force_per_span_N_m'],r),expected_q)

    def test_unloaded_rotor_exact_zero_and_wake_pairing(self):
        result = straight_dms(StraightRotor(1.,2.,.1,3),ZeroPolar(),4.,2.,streamtubes=6)
        self.assertEqual(result['status'],'converged')
        self.assertEqual(result['metrics']['cp'],0.)
        for up, down in zip(result['cells'][::2],result['cells'][1::2]):
            self.assertEqual(up['induction'],0.)
            self.assertEqual(up['wake_speed_m_s'],down['inlet_m_s'])
        self.assertFalse(result['actual_design_eligible'])

    def test_reference_fixture_values_and_strict_coverage(self):
        polar = NACA0021Fixture()
        self.assertAlmostEqual(polar.lookup(5,2000000.)['cl'],.55)
        self.assertAlmostEqual(polar.lookup(-5,2000000.)['cl'],-.55)
        self.assertAlmostEqual(polar.lookup(-5,2000000.)['cd'],.0081)
        with self.assertRaises(PolarUnavailable): polar.lookup(120,1000000.)
        with self.assertRaises(PolarUnavailable): polar.lookup(5,100000.)

    def test_archived_cell_balances_and_failed_refinement_metrics(self):
        root = Path('output/aero_dms_development/20261110/checked')
        data = json.loads((root/'development_refine_15.json').read_text())
        inputs = data['inputs']; rotor = inputs['rotor']
        for cell in data['cells']:
            ct = data['loading_factor']*rotor['blade_count']*cell['blade_force_x_N']/(
                rotor['height_m']*np.pi*inputs['rho_kg_m3']*rotor['radius_m']*
                np.sin(cell['theta_rad'])*cell['inlet_m_s']**2)
            self.assertAlmostEqual(ct,actuator_state(cell['induction'])['thrust_coefficient'],places=7)
        for up, down in zip(data['cells'][::2],data['cells'][1::2]):
            self.assertEqual(up['wake_speed_m_s'],down['inlet_m_s'])
        mean_q = data['loading_factor']*rotor['blade_count']/(2*data['streamtubes'])*sum(c['blade_torque_Nm'] for c in data['cells'])
        self.assertAlmostEqual(mean_q,data['metrics']['mean_torque_about_minus_y_Nm'])
        for n in [30,60,120]:
            result = json.loads((root/f'development_refine_{n}.json').read_text())
            self.assertEqual(result['status'],'incomplete')
            self.assertIsNone(result['metrics'])
            self.assertFalse(result['actual_design_eligible'])
