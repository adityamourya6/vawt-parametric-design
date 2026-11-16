import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_mesh_geometry import measure_contour
from aero.su2_backend import binary_hash
from aero.su2_residual_hotspots import read_mesh
from tools.audit_e387_mesh_construction import ROOT, SOURCE


class MeshGeometryTests(unittest.TestCase):
    def test_analytic_blunt_section_and_frame_invariance(self):
        angle = np.linspace(np.pi/2, 3*np.pi/2, 37)
        nose = np.column_stack([.2+.2*np.cos(angle), .2*np.sin(angle)])
        points = np.vstack([[1., -.01], [1., .01], nose])
        edges = np.column_stack([np.arange(len(points)), np.roll(np.arange(len(points)), -1)])
        result = measure_contour(points, edges)
        self.assertAlmostEqual(result['sampled_chord'], 1.)
        self.assertAlmostEqual(result['cap_length'], .02)
        self.assertEqual(result['cap_segments'], 1)
        theta = .7
        rotation = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
        transformed = 3*points@rotation.T + [7, -2]
        for boundary in [edges, edges[::-1, ::-1]]:
            actual = measure_contour(transformed, boundary)
            self.assertAlmostEqual(actual['sampled_chord'], 3.)
            self.assertAlmostEqual(actual['cap_gap_over_sampled_chord'], .02)
            self.assertAlmostEqual(actual['sampled_chord_angle_deg'], np.degrees(theta))
        bad = edges.copy(); bad[0, 1] = 2
        with self.assertRaises(ValueError):
            measure_contour(points, bad)

    def test_mesh_replay_and_solver_reference_projection(self):
        saved = json.loads((ROOT/'measurements.json').read_text())
        path = SOURCE/'ogrid_e387.su2'
        self.assertEqual(binary_hash(path), saved['mesh_sha256'])
        points, _, markers = read_mesh(path)
        actual = measure_contour(points, markers['Airfoil'])
        for key, value in actual.items():
            self.assertEqual(value, saved[key])
        self.assertEqual(actual['cap_segments'], 9)
        self.assertLess(actual['cap_max_line_deviation'], 1e-14)
        self.assertAlmostEqual(actual['dual_vertex_y_projection'], saved['logged_force_reference_area'], places=6)
        self.assertFalse(saved['benchmark_geometry_accepted'])
        self.assertFalse(saved['aerodynamic_validated'])
