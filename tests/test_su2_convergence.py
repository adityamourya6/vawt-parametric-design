import unittest
import numpy as np
import json
from pathlib import Path
from aero.su2_convergence import assess
from aero.su2_backend import read_history
from aero.su2_wall_probe import read_surface


def history():return [{'Inner_Iter':i,'CL':.5,'CD':.01,'CMz':-.05,'rms[Rho]':-14.,'rms[LM_1]':-7.,'rms[LM_2]':-7.} for i in range(300)]


class ConvergenceTests(unittest.TestCase):
    def test_extended_history_fails_force_and_transition_checks(self):
        root=Path('output/su2_convergence/20261111/sst_lm_1001')
        rows=read_history(root/'history.csv');self.assertEqual(len(rows),1001)
        result=assess(rows)
        self.assertFalse(result['steady_history_screen_passed'])
        self.assertGreater(result['force_checks']['CD']['max_successive_relative_mean_change'],.1)
        self.assertGreater(result['max_final_window_transition_log10_rms'],-2)
        self.assertFalse(result['qualified_polar_point'])

    def test_wall_and_mass_outputs_do_not_bypass_convergence_gate(self):
        root=Path('output/su2_convergence/20261111/final_probe')
        points,fields=read_surface(root/'surface_flow.vtk')
        self.assertEqual(len(points),824);self.assertLess(max(fields['Y_Plus']),1)
        report=json.loads((root/'wall_quality.json').read_text())
        self.assertFalse(report['converged_wall_resolution_accepted'])
        mass=read_history(root/'history.csv')[-1]['Avg_Massflow']
        self.assertTrue(np.isfinite(mass))
        self.assertFalse(report['mass_balance_verified'])

    def test_stationary_residual_qualified_history_not_physical_validation(self):
        result=assess(history())
        self.assertTrue(result['steady_history_screen_passed'])
        self.assertFalse(result['qualified_polar_point'])

    def test_drift_oscillation_residuals_and_missing_history_fail(self):
        rows=history()
        for r in rows:r['CL']+=r['Inner_Iter']*.0001
        self.assertFalse(assess(rows)['steady_history_screen_passed'])
        rows=history()
        for r in rows:r['CD']+=.001*np.sin(r['Inner_Iter']*.3)
        self.assertFalse(assess(rows)['steady_history_screen_passed'])
        rows=history();rows[-1]['rms[LM_2]']=-2.
        self.assertFalse(assess(rows)['steady_history_screen_passed'])
        rows=history();rows[-1]['Inner_Iter']=500
        self.assertFalse(assess(rows)['steady_history_screen_passed'])
        self.assertFalse(assess(history()[:21])['steady_history_screen_passed'])
