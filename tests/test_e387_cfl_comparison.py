import gzip
import hashlib
import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_cfl_comparison import diagnostics, SOURCE, CASES
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options
from aero.su2_convergence import assess

ROOT = Path('output/e387_cfl_comparison/20261115/matched100')


class CFLComparisonTests(unittest.TestCase):
    def test_diagnostic_trends_and_invalid_sequences(self):
        rows = [{'Inner_Iter': float(i), 'CL': 1.+.01*i, 'CD': .1, 'CMz': -.08,
                 'rms[Rho]': -5.-.1*i, 'rms[LM_1]': -4.-.1*i, 'rms[LM_2]': -1.+.1*i}
                for i in range(20)]
        result = diagnostics(rows)
        self.assertAlmostEqual(result['fields']['rms[Rho]']['last_minus_first_mean'], -1.)
        self.assertAlmostEqual(result['fields']['rms[LM_2]']['last_minus_first_mean'], 1.)
        self.assertAlmostEqual(result['fields']['CL']['last_minus_first_mean'], .1)
        with self.assertRaises(ValueError): diagnostics(rows[:19])
        with self.assertRaises(ValueError): diagnostics(rows, 0)
        bad = [dict(row) for row in rows]; bad[5]['Inner_Iter'] = 7.
        with self.assertRaises(ValueError): diagnostics(bad)
        bad = [dict(row) for row in rows]; bad[5]['CL'] = np.nan
        with self.assertRaises(ValueError): diagnostics(bad)

    def test_archived_controlled_forks_and_no_qualification(self):
        spec = json.loads((ROOT/'experiment.json').read_text())
        report = json.loads((ROOT/'comparison.json').read_text())
        self.assertEqual(binary_hash(SOURCE/'run/restart_flow.dat'), spec['source_restart_sha256'])
        left, right = options(ROOT/'cfl1/case.cfg'), options(ROOT/'cfl0p25/case.cfg')
        self.assertEqual({k for k in left.keys() | right.keys() if left.get(k) != right.get(k)}, {'CFL_NUMBER'})
        for label, cfl in CASES:
            folder = ROOT/label; opts = options(folder/'case.cfg')
            self.assertEqual(opts['RESTART_SOL'], 'YES')
            self.assertEqual(opts['CFL_ADAPT'], 'NO')
            self.assertEqual(opts['LINEAR_SOLVER_ITER'], '20')
            self.assertEqual(binary_hash(folder/'restart_input.dat'), spec['source_restart_sha256'])
            self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(), spec['mesh_sha256'])
            rows = read_history(folder/'history.csv')
            self.assertEqual(len(rows), 100)
            for row in rows:
                self.assertEqual(row['Min CFL'], cfl)
                self.assertEqual(row['Max CFL'], cfl)
            self.assertEqual(diagnostics(rows), report['cases'][label]['diagnostics'])
            self.assertEqual(assess(rows), report['cases'][label]['branch_history_screen'])
            self.assertFalse(assess(rows)['steady_history_screen_passed'])
            self.assertEqual(inspect_restart(folder/'restart_flow.dat', spec['mesh_points']), report['cases'][label]['restart'])
        budget = report['nominal_budget_comparison']
        self.assertEqual(diagnostics(read_history(ROOT/'cfl1/history.csv')[:25]), budget['control_diagnostics'])
        self.assertEqual(budget['control_updates']*1., budget['lower_cfl_updates']*.25)
        for value in report['initial_local_step_lower_over_control'].values():
            self.assertAlmostEqual(value, .25, places=8)
        for key, values in budget['endpoint_fields'].items():
            self.assertEqual(values['control'], read_history(ROOT/'cfl1/history.csv')[24][key])
            self.assertEqual(values['lower_cfl'], read_history(ROOT/'cfl0p25/history.csv')[99][key])
        self.assertTrue(report['source_endpoint_preserved'])
        self.assertTrue(report['source_case_preserved'])
        self.assertTrue(report['source_wall_preserved'])
        self.assertTrue(all(v == 0 for v in report['control_first_history_difference_from_saved_restart_probe'].values()))
        self.assertFalse(report['aerodynamic_validated'])
        self.assertFalse(report['actual_design_eligible'])
        self.assertIsNone(report['qualified_coefficients'])
