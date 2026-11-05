import sys
import unittest
import csv
import json
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from build_helical_rotor import rotation
from check_support_coverage import coverage_decision, mesh_metrics
from verify_helical_candidate import artifact_sha256


class CoverageTests(unittest.TestCase):
    def test_recorded_meshes_and_contacts_reproduce_all_coverage_gates(self):
        root = Path(__file__).resolve().parents[1]
        for n, run in [(2, 'supported2native'), (3, 'supported3native'), (4, 'supported4verified')]:
            with self.subTest(blade_count=n):
                out = root/'output/helical_supports'/run
                native = json.loads((out/'validation.json').read_text())
                report = json.loads((out/'coverage.json').read_text())
                self.assertTrue(report['passed_sampled_interface_coverage'])
                self.assertEqual(report['source_validation_sha256'], artifact_sha256(out/'validation.json'))
                self.assertEqual(report['source_native_sha256'], native['sha256'])
                self.assertEqual(report['source_section_sha256'], native['section_sha256'])
                for name, digest in native['sha256'].items():
                    self.assertEqual(artifact_sha256(out/name), digest)
                self.assertEqual(len(report['interfaces']), 4*n)
                for name, digest in report['sha256'].items():
                    self.assertEqual(artifact_sha256(out/name), digest)
                with (out/'coverage_samples.csv').open(newline='') as stream:
                    rows = list(csv.DictReader(stream))
                self.assertEqual(len(rows), 101*4*n)
                with np.load(out/'coverage_meshes.npz', allow_pickle=False) as meshes:
                    self.assertEqual(len(meshes.files), 8*n)
                    for interface in report['interfaces']:
                        index, kind = interface['arm_index'], interface['interface']
                        heading = np.radians(native['arms'][index]['heading_deg'])
                        direction = [np.cos(heading), 0., np.sin(heading)]
                        areas = []
                        for level in [0, 1]:
                            measured = mesh_metrics(meshes[f'arm{index}_{kind}_level{level}'], direction)
                            for key in ['area_mm2', 'projected_area_mm2', 'triangle_count']:
                                self.assertAlmostEqual(measured[key], interface['mesh_levels'][level][key])
                            areas.append(measured['projected_area_mm2'])
                        errors = [float(r['target_gap_mm']) for r in rows if int(r['arm_index']) == index and r['interface'] == kind]
                        self.assertEqual(len(errors), 101)
                        fraction, change, passed = coverage_decision(areas, interface['expected_ellipse_projected_area_mm2'], errors)
                        self.assertTrue(passed)
                        self.assertAlmostEqual(fraction, interface['fine_projected_coverage_fraction'])
                        self.assertAlmostEqual(change, interface['relative_projected_area_change'])

    def test_projection_is_invariant_under_rigid_rotation_and_translation(self):
        triangles = np.array([[[0., 0., 0.], [0., 3., 0.], [0., 3., 4.]],
                              [[0., 0., 0.], [0., 3., 4.], [0., 0., 4.]]])
        result = mesh_metrics(triangles, [1., 0., 0.])
        self.assertAlmostEqual(result['area_mm2'], 12.)
        self.assertAlmostEqual(result['projected_area_mm2'], 12.)
        matrix = rotation(.71)
        moved = mesh_metrics(triangles @ matrix+[41., -28., 9.], np.array([1., 0., 0.]) @ matrix)
        self.assertAlmostEqual(moved['area_mm2'], 12.)
        self.assertAlmostEqual(moved['projected_area_mm2'], 12.)

    def test_ellipse_refinement_and_rejection_of_partial_coverage_or_gaps(self):
        expected = np.pi*15*4
        areas = []
        for n in [128, 512]:
            t = np.linspace(0, 2*np.pi, n+1)
            perimeter = np.column_stack([np.zeros(n+1), 4*np.sin(t), 15*np.cos(t)])
            triangles = np.stack([np.zeros((n, 3)), perimeter[:-1], perimeter[1:]], axis=1)
            areas.append(mesh_metrics(triangles, [1., 0., 0.])['projected_area_mm2'])
        self.assertTrue(coverage_decision(areas, expected, [0.]*101)[2])
        self.assertFalse(coverage_decision(np.array(areas)*.5, expected, [0.]*101)[2])
        self.assertFalse(coverage_decision(areas, expected, [0.]*100+[.01])[2])
        self.assertFalse(coverage_decision(areas, expected, [0.]*100)[2])
        self.assertFalse(coverage_decision(areas, expected, [float('nan')]*101)[2])
        self.assertFalse(coverage_decision([expected*.98, expected], expected, [0.]*101)[2])

    def test_invalid_mesh_or_projection_is_rejected(self):
        with self.assertRaises(ValueError):
            mesh_metrics([], [1., 0., 0.])
        with self.assertRaises(ValueError):
            mesh_metrics(np.full((1, 3, 3), np.nan), [1., 0., 0.])
        with self.assertRaises(ValueError):
            mesh_metrics(np.zeros((1, 3, 3)), [2., 0., 0.])
