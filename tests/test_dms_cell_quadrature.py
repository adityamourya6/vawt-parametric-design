import json
from pathlib import Path
import unittest
import numpy as np
from scipy.integrate import quad
from aero.benchmark_polars import NACA0021Fixture
from aero.momentum import actuator_state
from aero.dms import StraightRotor,straight_dms
from aero.dms_cell_audit import finite_cell_loading


class QuadratureTests(unittest.TestCase):
    def test_loaded_cell_balance_and_independent_torque_integral(self):
        root=Path('output/aero_cell_quadrature/20261111')
        d=json.loads((root/'piecewise_order8/development_refine_15.json').read_text())
        self.assertEqual(d['status'],'converged')
        cell=d['cells'][0];i=d['inputs'];g=i['rotor'];p=NACA0021Fixture()
        ct=finite_cell_loading(i,cell,cell['induction'],p,d['loading_factor'],15,order=8)
        self.assertAlmostEqual(ct,actuator_state(cell['induction'])['thrust_coefficient'],places=7)
        v=cell['inlet_m_s']*(1-cell['induction']);orbital=i['tsr']*i['wind_m_s']
        def torque(theta):
            wc=orbital+v*np.cos(theta);wn=v*np.sin(theta)
            speed=np.hypot(wc,wn);alpha=np.arctan2(wn,wc)
            po=p.lookup(float(np.degrees(alpha)),float(i['rho_kg_m3']*speed*g['chord_m']/i['mu_Pa_s']))
            return .5*i['rho_kg_m3']*g['chord_m']*speed**2*g['radius_m']*g['height_m']*(po['cl']*np.sin(alpha)-po['cd']*np.cos(alpha))
        half=np.pi/30;center=cell['theta_rad']
        reference=quad(torque,center-half,center+half,epsabs=1e-12)[0]/(2*half)
        # Tabulated polar slope breaks limit fixed-order Gauss accuracy.
        # This local check declares 0.05% relative integration tolerance.
        self.assertAlmostEqual(reference,cell['blade_torque_Nm'],delta=abs(reference)*5e-4)

    def test_all_refined_campaigns_keep_failures_null(self):
        rows=json.loads(Path('output/aero_cell_quadrature/20261111/summary.json').read_text())
        self.assertEqual(len(rows),36)
        for row in rows:
            if row['case'] in ['development_refine_30','development_refine_60','development_refine_120']:
                self.assertIsNone(row['cp'])
                self.assertEqual(row['status'],'incomplete')
        extended=json.loads(Path('output/aero_cell_quadrature/20261111/domain_extension/summary.json').read_text())
        self.assertEqual(len(extended),12)
        for row in extended:
            if row['a_max']==.999 or row['case'] in ['development_refine_30','development_refine_60','development_refine_120']:
                self.assertIsNone(row['cp'])

    def test_invalid_quadrature_rejected(self):
        for order in [0,17,4.,True]:
            with self.assertRaises(ValueError):
                straight_dms(StraightRotor(1.,2.,.1,3),None,3.,2.,quadrature_order=order)
