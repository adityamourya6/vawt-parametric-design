import json
from pathlib import Path
import unittest
from aero.e387_lowmach_linear_probe import CONTROL
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options
from aero.su2_convergence import assess

ROOT = Path('output/e387_lowmach_linear_probe/20261116/cap80')


class LinearProbeTests(unittest.TestCase):
    def test_same_start_isolated_cap_and_replayed_evidence(self):
        spec = json.loads((ROOT/'experiment.json').read_text()); report = json.loads((ROOT/'analysis.json').read_text())
        folder = ROOT/'run'; batch = json.loads((folder/'run.json').read_text())
        self.assertEqual(batch['status'],'batch_completed'); self.assertEqual(batch['iteration_offset'],702)
        self.assertEqual(binary_hash(folder/'restart_input.dat'), spec['control_sha256']['restart_input.dat'])
        self.assertEqual(batch['input_sha256']['restart_input.dat'], spec['control_sha256']['restart_input.dat'])
        self.assertEqual(binary_hash(folder/'case.cfg'), batch['input_sha256']['case.cfg'])
        for name,sha in spec['control_sha256'].items(): self.assertEqual(binary_hash(CONTROL/name),sha)
        a,b = options(CONTROL/'case.cfg'), options(folder/'case.cfg')
        self.assertEqual({k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}, {'ITER','LINEAR_SOLVER_ITER'})
        self.assertEqual(b['ITER'],'5'); self.assertEqual(b['LINEAR_SOLVER_ITER'],'80')
        self.assertEqual(b['LINEAR_SOLVER_ERROR'],'1E-6'); self.assertEqual(b['LOW_MACH_PREC'],'YES')
        rows = read_history(folder/'history.csv'); control = read_history(CONTROL/'history.csv')[:5]
        self.assertEqual(len(rows),5); self.assertEqual(rows[0]['rms[Rho]'],control[0]['rms[Rho]'])
        for index,record in enumerate(report['matched_records']):
            for key,pair in record.items():
                self.assertEqual(pair, {'cap20':control[index][key], 'cap80':rows[index][key]})
        self.assertEqual({key:sum(r[key] > -6 for r in rows) for key in report['linear_target_misses']}, report['linear_target_misses'])
        self.assertEqual(inspect_restart(folder/'restart_flow.dat',175775),report['restart'])
        self.assertEqual(assess(rows),report['history_screen'])
        self.assertTrue(all(report['source_preserved'].values()))
        self.assertFalse(report['aerodynamic_validated']); self.assertFalse(report['actual_design_eligible'])
        self.assertIsNone(report['qualified_coefficients'])
