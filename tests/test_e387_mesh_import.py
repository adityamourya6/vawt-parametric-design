import gzip
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from aero.e387_mesh_import import campaign, ROOT
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options


class MeshImportTests(unittest.TestCase):
    def test_reject_mesh_before_running_solver(self):
        with patch('aero.e387_mesh_import.run') as solver:
            with self.assertRaises(ValueError):
                campaign('pilot13')
            solver.assert_not_called()

    def test_archived_import_identity_and_no_polar_release(self):
        folder = ROOT/'import_probe'
        run = json.loads((folder/'run.json').read_text())
        spec = json.loads((ROOT/'import_spec.json').read_text())
        assessment = json.loads((ROOT/'import_assessment.json').read_text())
        archive = json.loads((ROOT/spec['selected_pilot']/'archive.json').read_text())
        self.assertEqual(run['status'], 'batch_completed')
        self.assertEqual(run['exit_code'], 0)
        self.assertTrue(run['version_banner_verified'])
        self.assertEqual(len(read_history(folder/'history.csv')), 1)
        self.assertEqual(run['input_sha256']['case.cfg'], binary_hash(folder/'case.cfg'))
        self.assertEqual(run['input_sha256']['mesh.su2'], archive['mesh_sha256'])
        self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(), archive['mesh_sha256'])
        opts = options(folder/'case.cfg')
        for key, value in spec['settings_overrides'].items():
            self.assertEqual(opts[key], ''.join(value.split()))
        self.assertEqual(opts['ITER'], '1')
        self.assertEqual(opts['RESTART_SOL'], 'NO')
        self.assertEqual(assessment['surface_export_sha256'], binary_hash(folder/'surface_flow.vtk'))
        self.assertLess(assessment['max_exported_wall_to_mesh_node_distance'], 1e-6)
        for record in [run, assessment]:
            self.assertFalse(record['aerodynamic_validated'])
            self.assertFalse(record['actual_design_eligible'])
        self.assertIsNone(assessment['qualified_coefficients'])
