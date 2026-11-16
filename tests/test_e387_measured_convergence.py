import gzip
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import unittest
import numpy as np
from aero.e387_measured_convergence import FIELDS, SOURCE, inspect_restart
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options
from aero.su2_convergence import assess

ROOT = Path('output/e387_measured_convergence/20261115/block01')


def binary_fixture(data, names=FIELDS):
    header = struct.pack('<5i', 535532, 10, len(data), 8, 0)
    fields = b''.join(name.encode().ljust(33, b'\0') for name in names)
    return header+fields+np.asarray(data, dtype='<f8').tobytes()+b'trailing metadata'


class MeasuredConvergenceTests(unittest.TestCase):
    def test_restart_contract_finite_and_layout_guards(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'restart.dat'
            data = np.arange(20.).reshape(2, 10)
            path.write_bytes(binary_fixture(data))
            result = inspect_restart(path, 2)
            self.assertEqual(result['point_count'], 2)
            self.assertEqual(result['field_ranges']['LM_Re_t'], [9., 19.])
            with self.assertRaises(ValueError):
                inspect_restart(path, 3)
            path.write_bytes(binary_fixture(data)[:355])
            with self.assertRaises(ValueError):
                inspect_restart(path, 2)
            data[0, 0] = np.nan; path.write_bytes(binary_fixture(data))
            with self.assertRaises(ValueError):
                inspect_restart(path, 2)
            path.write_bytes(binary_fixture(np.ones((2,10)), names=['wrong']+FIELDS[1:]))
            with self.assertRaises(ValueError):
                inspect_restart(path, 2)

    def test_archived_block_controls_and_restart(self):
        spec = json.loads((ROOT/'experiment.json').read_text())
        saved = json.loads((ROOT/'assessment.json').read_text())
        batch = json.loads((ROOT/'run/run.json').read_text())
        before, after = options(SOURCE/'import_probe/case.cfg'), options(ROOT/'run/case.cfg')
        changes = {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}
        self.assertEqual(changes, {'ITER', 'OUTPUT_FILES'})
        self.assertEqual(after['ITER'], '301')
        self.assertEqual(after['CFL_NUMBER'], '1.0')
        self.assertEqual(after['CFL_ADAPT'], 'NO')
        self.assertEqual(after['RESTART_SOL'], 'NO')
        self.assertEqual(batch['status'], 'batch_completed')
        self.assertEqual(binary_hash(SOURCE/'import_probe/case.cfg'), spec['import_case_sha256'])
        self.assertEqual(binary_hash(SOURCE/'import_probe/surface_flow.vtk'), spec['initial_wall_sha256'])
        mesh = gzip.decompress((ROOT/'run/mesh.su2.gz').read_bytes())
        self.assertEqual(hashlib.sha256(mesh).hexdigest(), spec['mesh_sha256'])
        rows = read_history(ROOT/'run/history.csv')
        self.assertEqual(len(rows), 301)
        np.testing.assert_array_equal([r['Inner_Iter'] for r in rows], np.arange(301))
        self.assertEqual(assess(rows), saved['history_screen'])
        self.assertEqual(inspect_restart(ROOT/'run/restart_flow.dat', spec['mesh_points']), saved['restart'])
        self.assertTrue(all(v == 0 for v in saved['fresh_startup_difference_from_import'].values()))
        self.assertTrue(saved['source_case_preserved'])
        self.assertTrue(saved['source_wall_preserved'])
        self.assertEqual(binary_hash(ROOT/'run/surface_flow.vtk'), saved['surface_sha256'])
        self.assertFalse(saved['wall']['converged_wall_resolution_accepted'])
        self.assertFalse(saved['aerodynamic_validated'])
        self.assertFalse(saved['actual_design_eligible'])
        self.assertIsNone(saved['qualified_coefficients'])

    def test_isolated_restart_load_and_endpoint_preservation(self):
        saved = json.loads((ROOT/'restart_readiness.json').read_text())
        probe = json.loads((ROOT/'restart_probe/run.json').read_text())
        self.assertTrue(saved['restart_load_and_update_completed'])
        self.assertTrue(saved['endpoint_preserved'])
        self.assertTrue(saved['copied_restart_input_matches_endpoint'])
        self.assertEqual(probe['history_rows'], 1)
        self.assertEqual(probe['iteration_offset'], 301)
        self.assertEqual(saved['probe_endpoint_update_count'], 302)
        self.assertEqual(binary_hash(ROOT/'restart_probe/restart_input.dat'),
                         binary_hash(ROOT/'run/restart_flow.dat'))
        self.assertFalse(saved['continuous_restart_trajectory_qualified'])
        self.assertFalse(saved['aerodynamic_validated'])
