import gzip
import hashlib
import json
from pathlib import Path
import unittest
from aero.e387_acceleration_continuation import SOURCE, PROTECTED
from aero.e387_cfl_comparison import diagnostics
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_surface_stabilization import wall_comparison

ROOT = Path('output/e387_acceleration_continuation/20261116/block01')


class ContinuationTests(unittest.TestCase):
    def test_immutable_inputs_and_single_option_change(self):
        spec = json.loads((ROOT/'experiment.json').read_text())
        folder = ROOT/'run'; batch = json.loads((folder/'run.json').read_text())
        self.assertEqual(batch['status'], 'batch_completed')
        self.assertEqual(batch['iteration_offset'], 401)
        self.assertEqual(batch['executable_sha256'], spec['executable_sha256'])
        self.assertEqual(set(spec['source_sha256']), set(PROTECTED))
        for name, sha in spec['source_sha256'].items():
            self.assertEqual(binary_hash(SOURCE/name), sha)
        self.assertEqual(binary_hash(folder/'restart_input.dat'), spec['source_sha256']['restart_flow.dat'])
        for name in ['case.cfg', 'restart_input.dat']:
            self.assertEqual(binary_hash(folder/name), batch['input_sha256'][name])
        self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(), spec['mesh_sha256'])
        self.assertEqual(spec['mesh_sha256'], batch['input_sha256']['mesh.su2'])
        a, b = options(SOURCE/'case.cfg'), options(folder/'case.cfg')
        self.assertEqual({k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}, {'ITER'})
        self.assertEqual(b['ITER'], '301'); self.assertEqual(b['CFL_NUMBER'], '2.0')
        self.assertEqual(b['CFL_ADAPT'], 'NO')

    def test_full_history_screen_and_endpoint_replay(self):
        report = json.loads((ROOT/'analysis.json').read_text()); folder = ROOT/'run'
        rows = read_history(folder/'history.csv')
        self.assertEqual(len(rows), 301)
        self.assertTrue(all(r['Min CFL'] == 2 and r['Max CFL'] == 2 for r in rows))
        self.assertEqual(assess(rows), report['history_screen'])
        self.assertEqual(report['history_screen']['policy']['window'], 100)
        self.assertEqual(report['history_screen']['policy']['required_windows'], 3)
        self.assertEqual(diagnostics(rows), report['diagnostics'])
        self.assertEqual(inspect_restart(folder/'restart_flow.dat', 175775), report['restart'])
        self.assertEqual(wall_comparison(SOURCE/'surface_flow.vtk', folder/'surface_flow.vtk'), report['wall_changes_from_source'])
        self.assertEqual({k: sum(r[k] > -6 for r in rows) for k in report['linear_target_misses']}, report['linear_target_misses'])
        self.assertTrue(all(report['source_preserved'].values()))
        self.assertEqual(report['lineage_completed_updates'], 702)
        self.assertFalse(report['aerodynamic_validated']); self.assertFalse(report['actual_design_eligible'])
        self.assertIsNone(report['qualified_coefficients'])
