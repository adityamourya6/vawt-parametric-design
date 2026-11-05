import csv
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from verify_helical_candidate import artifact_sha256
from check_support_coverage import coverage_decision, mesh_metrics


class RecordedSweepTests(unittest.TestCase):
    def test_native_attempts_preserve_default_reproduction_and_rejections(self):
        manifest = json.loads((ROOT/'output/helical_sweeps/20261105/manifest.json').read_text())
        self.assertEqual(len(manifest['cases']), 11)
        for case in manifest['cases']:
            out = ROOT/'output/native_loft_reconstruction'/case['run']
            inputs = json.loads((out/'inputs.json').read_text())
            self.assertEqual(inputs['design']['parameters'], case['parameters'])
            self.assertEqual(inputs['design']['outer_radius_limit_mm'], 137.9674914715258)
            if (out/'failure.json').exists():
                failure = json.loads((out/'failure.json').read_text())
                self.assertEqual(failure['stage'], 'create_loft')
                diagnostic = json.loads((out/'diagnostic_save.json').read_text())
                self.assertTrue(diagnostic['saved'])
                self.assertEqual(diagnostic['save_errors'], 0)
                self.assertEqual(artifact_sha256(out/'failed_trial.SLDPRT'), diagnostic['sha256'])
            else:
                gate = json.loads((out/'candidate_verification.json').read_text())
                for name, digest in gate['sha256'].items():
                    self.assertEqual(artifact_sha256(out/name), digest)
        baseline = json.loads((ROOT/'output/native_loft_reconstruction/doe1105base/comparison.json').read_text())
        self.assertTrue(baseline['passed'])
        self.assertEqual(baseline['sample_count'], 21594)
        self.assertLess(baseline['max_distance_mm'], 1e-6)
        outside = json.loads((ROOT/'output/native_loft_reconstruction/doe1105c07/envelope.json').read_text())
        self.assertEqual(outside['status'], 'outside')
        self.assertGreater(outside['sampled_radius_mm'], outside['outer_radius_limit_mm'])

    def test_final_summary_has_no_unassessed_case_or_false_full_pipeline_pass(self):
        study = ROOT/'output/helical_sweeps/20261105'
        report = json.loads((study/'results.json').read_text())
        self.assertEqual(report['manifest_sha256'], artifact_sha256(study/'manifest.json'))
        self.assertEqual(len(report['cases']), 11)
        self.assertEqual(report['counts']['pending'], 0)
        with (study/'results.csv').open(newline='') as stream:
            self.assertEqual(len(list(csv.DictReader(stream))), 11)
        for row in report['cases']:
            self.assertNotEqual(row['evaluation_status'], 'pending')
            for name, digest in row['artifacts'].items():
                self.assertEqual(artifact_sha256(ROOT/name), digest)
            if row['all_requested_geometric_gates_pass']:
                self.assertTrue(all(row[k] for k in ['native_blade_pass','blade_gate_pass','rotor_pass','supports_pass','coverage_pass']))
                self.assertFalse(row['failure_stage'])
                self.assertTrue(all(stage['exit_code'] == 0 for stage in row['stages'].values()))
                out = ROOT/'output/helical_supports'/row['run']
                native, coverage = [json.loads((out/name).read_text()) for name in ['validation.json','coverage.json']]
                self.assertTrue(native['accepted_native_contact_and_nonoverlap'])
                self.assertTrue(coverage['passed_sampled_interface_coverage'])
                self.assertEqual(native['body_count'], 3*row['blade_count']+1)
                self.assertEqual(len(coverage['interfaces']), 4*row['blade_count'])
                self.assertGreaterEqual(native['conservative_radial_clearance_mm'], 0.)
                for record in [native, coverage]:
                    for name, digest in record['sha256'].items():
                        self.assertEqual(artifact_sha256(out/name), digest)
                with (out/'coverage_samples.csv').open(newline='') as stream:
                    samples = list(csv.DictReader(stream))
                with np.load(out/'coverage_meshes.npz', allow_pickle=False) as meshes:
                    for interface in coverage['interfaces']:
                        index, kind = interface['arm_index'], interface['interface']
                        angle = np.radians(native['arms'][index]['heading_deg'])
                        direction = [np.cos(angle), 0., np.sin(angle)]
                        areas = []
                        for level in [0, 1]:
                            metrics = mesh_metrics(meshes[f'arm{index}_{kind}_level{level}'], direction)
                            self.assertAlmostEqual(metrics['projected_area_mm2'], interface['mesh_levels'][level]['projected_area_mm2'])
                            areas.append(metrics['projected_area_mm2'])
                        errors = [float(p['target_gap_mm']) for p in samples if int(p['arm_index'])==index and p['interface']==kind]
                        self.assertEqual(len(errors), 101)
                        self.assertTrue(coverage_decision(areas, interface['expected_ellipse_projected_area_mm2'], errors)[2])
            else:
                self.assertTrue(row['failure_stage'])
                self.assertTrue(any(stage['exit_code'] != 0 for stage in row['stages'].values()))

    def test_native_bulk_guide_transport_matches_original_control_samples(self):
        folder = ROOT/'output/helical_sweeps/20261105/transport_parity'
        report = json.loads((folder/'comparison.json').read_text())
        source = ROOT/'output/native_loft_reconstruction/doe1105c01/guide_samples.csv'
        native = folder/'livecontrol/guide_native_bulk.csv'
        self.assertEqual(artifact_sha256(source), report['reference_sha256'])
        self.assertEqual(artifact_sha256(native), report['bulk_csv_sha256'])
        reference = np.loadtxt(source, delimiter=',', skiprows=1)[:, 1:4]
        sampled = np.loadtxt(native, delimiter=',')[:, 1:]*1000
        self.assertEqual(sampled.shape, (1001, 3))
        errors = np.linalg.norm(reference-sampled, axis=1)
        self.assertLess(errors.max(), 1e-9)
        self.assertAlmostEqual(errors.max(), report['max_distance_mm'], places=15)
