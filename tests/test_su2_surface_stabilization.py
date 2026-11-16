import json
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_surface_stabilization import SOURCE, wall_comparison

ROOT = Path('output/su2_linear_effort/20261115/surface_stabilization')


class SurfaceStabilizationTests(unittest.TestCase):
    def test_wall_changes_and_coordinate_guard(self):
        points = np.array([[0., 0., 0.], [1., 0., 0.]])
        keys = ['Pressure_Coefficient', 'Skin_Friction_Coefficient',
                'LM_gamma', 'LM_gamma_eff', 'Y_Plus']
        a = {key: np.ones(2) for key in keys}
        b = {key: np.full(2, 1.25) for key in keys}
        with patch('aero.su2_surface_stabilization.read_surface',
                   side_effect=[(points, a), (points, b)]):
            result = wall_comparison('initial', 'final')
        for value in result['fields'].values():
            self.assertAlmostEqual(value['relative_l2_change'], .25)
            self.assertEqual(value['max_absolute_change'], .25)
        with patch('aero.su2_surface_stabilization.read_surface',
                   side_effect=[(points, a), (points + 1, b)]):
            with self.assertRaises(ValueError):
                wall_comparison('initial', 'final')

    def test_archived_controls_and_assessment(self):
        spec = json.loads((ROOT/'experiment.json').read_text())
        saved = json.loads((ROOT/'assessment.json').read_text())
        self.assertEqual(binary_hash(SOURCE/'restart_flow.dat'), spec['checkpoint_sha256'])
        before, after = options(SOURCE/'case.cfg'), options(ROOT/'interval/case.cfg')
        changes = {key: {'old': before.get(key), 'new': after.get(key)}
                   for key in before.keys() | after.keys() if before.get(key) != after.get(key)}
        self.assertEqual(set(changes), {'ITER', 'OUTPUT_FILES'})
        self.assertEqual(changes['ITER']['new'], '300')
        self.assertEqual(changes['OUTPUT_FILES']['new'], '(RESTART)')
        rows = read_history(ROOT/'interval/history.csv')
        self.assertEqual(len(rows), 300)
        initial = read_history(ROOT/'initial/probe/history.csv')[0]
        for key in ['CL', 'CD', 'rms[Rho]', 'rms[LM_1]', 'rms[LM_2]']:
            self.assertEqual(initial[key], rows[0][key])
        self.assertEqual(assess(rows), saved['history_screen'])
        self.assertEqual(wall_comparison(ROOT/'initial/probe/surface_flow.vtk',
                                        ROOT/'endpoint/probe/surface_flow.vtk'), saved['wall_changes'])
        for name in ['initial', 'endpoint']:
            manifest = json.loads((ROOT/name/'export_manifest.json').read_text())
            self.assertEqual(binary_hash(ROOT/name/'probe/surface_flow.vtk'), manifest['surface_vtk_sha256'])
            self.assertEqual(binary_hash(ROOT/name/'probe/flow.vtk.gz'), manifest['compressed_sha256'])
            self.assertTrue(manifest['source_preserved'])
        self.assertTrue(saved['source_preserved'])
        self.assertFalse(saved['aerodynamic_validated'])
        self.assertFalse(saved['actual_design_eligible'])
        self.assertIsNone(saved['qualified_coefficients'])
