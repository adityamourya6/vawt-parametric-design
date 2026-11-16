import unittest
import json
from pathlib import Path
import numpy as np
from aero.e387_reference_contours import reconstruct
from aero.su2_backend import binary_hash


class ReferenceContourTests(unittest.TestCase):
    def test_printed_knots_finite_edge_and_sampling_refinement(self):
        for kind, gap in [('design', .00166), ('measured', .00245)]:
            for power in [1., .5]:
                points, report = reconstruct(kind, parameter_power=power)
                np.testing.assert_array_equal(points[0], points[-1])
                self.assertAlmostEqual(points[0, 1]-points[-2, 1], gap)
                self.assertEqual(points[:, 0].min(), 0.)
                self.assertEqual(points[:, 0].max(), 1.)
                self.assertLess(report['max_table_knot_error'], 1e-14)
                self.assertEqual(report['unique_table_knots'], 56)
                _, finer = reconstruct(kind, samples=1601, parameter_power=power)
                self.assertLess(abs(finer['enclosed_area']/report['enclosed_area']-1), 1e-4)
                self.assertTrue(report['geometry_screen_passed'])
                self.assertFalse(report['cfd_mesh_accepted'])
                self.assertFalse(report['aerodynamic_validated'])

    def test_reject_implicit_shape_and_unsupported_sampling(self):
        for kwargs in [{'kind': 'naca'}, {'kind': 'design', 'samples': 5},
                       {'kind': 'design', 'parameter_power': 2}]:
            with self.assertRaises(ValueError):
                reconstruct(**kwargs)

    def test_archived_exports_match_sources_and_contract(self):
        root = Path('output/e387_reference_contours/20261115')
        reports = json.loads((root/'contours.json').read_text())
        for name, saved in reports.items():
            points, report = reconstruct(saved['ordinate_choice'], parameter_power=saved['parameter_power'])
            self.assertEqual(binary_hash(root/f'{name}.csv'), saved['export_sha256'])
            exported = np.loadtxt(root/f'{name}.csv', delimiter=',', skiprows=1)
            np.testing.assert_allclose(exported, points, rtol=1e-15, atol=1e-16)
            for key, value in report.items():
                self.assertEqual(value, saved[key])
