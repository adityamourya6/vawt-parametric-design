import gzip
import hashlib
import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_hybrid_residuals import node_metrics, residual_summary, turbulence_samples, SOURCE
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options

ROOT = Path('output/e387_hybrid_residuals/20261115/endpoint401')


class HybridResidualTests(unittest.TestCase):
    def test_triangle_quad_winding_and_incident_metrics(self):
        points = np.array([[0,0],[1,0],[0,1],[1,1],[2,0],[2,1]], float)
        for triangle in [[0,1,2], [2,1,0]]:
            minimum, maximum, overall, counts = node_metrics(points, [triangle, [1,4,5,3]])
            self.assertAlmostEqual(overall, 1/np.sqrt(2))
            self.assertAlmostEqual(minimum[1], 1/np.sqrt(2))
            self.assertAlmostEqual(maximum[1], np.sqrt(2))
            self.assertEqual(minimum[4], 1.)
            self.assertEqual(counts, {'3':1, '4':1})

    def test_region_shares_and_history_normalization_guard(self):
        values = np.arange(1.,5.); log = float(np.log10(np.sqrt(7.5)))
        result = residual_summary(values, log, {'first_two': np.array([True, True, False, False])})
        self.assertAlmostEqual(result['regions']['first_two']['squared_residual_share'], 5/30)
        self.assertAlmostEqual(result['top_one_percent_squared_residual_share'], 16/30)
        with self.assertRaises(ValueError): residual_summary(values, log+1, {})
        with self.assertRaises(ValueError): residual_summary(np.zeros(4), log, {})

    def test_tke_intensity_and_scaling_guard(self):
        points = np.array([[-25,0,0],[-.3,0,0]])
        fields = {'Density': np.ones(2), 'Momentum': np.array([[3.,0,0],[3.,0,0]]),
                  'Velocity': np.array([[3.,0,0],[3.,0,0]]), 'Turb_Kin_Energy': np.full(2,1.5*(3*.0006)**2)}
        result = turbulence_samples(points,fields)
        for region in result['regions'].values():
            np.testing.assert_allclose(region['tu_percent_quantiles'], .06)
        fields['Velocity'] *= 2
        with self.assertRaises(ValueError): turbulence_samples(points,fields)

    def test_archived_probe_identities_and_residual_rms(self):
        spec = json.loads((ROOT/'experiment.json').read_text())
        manifest = json.loads((ROOT/'exports.json').read_text())
        saved = json.loads((ROOT/'localization.json').read_text())
        self.assertEqual(binary_hash(SOURCE/'restart_flow.dat'), spec['checkpoint_sha256'])
        self.assertEqual(binary_hash(SOURCE/'case.cfg'), spec['source_case_sha256'])
        self.assertTrue(manifest['source_checkpoint_preserved'])
        self.assertTrue(manifest['source_case_preserved'])
        self.assertEqual(binary_hash(ROOT/'probe/restart_input.dat'), spec['checkpoint_sha256'])
        packed = (ROOT/'probe/flow.vtk.gz').read_bytes()
        self.assertEqual(hashlib.sha256(packed).hexdigest(), manifest['compressed_volume_sha256'])
        self.assertEqual(hashlib.sha256(gzip.decompress(packed)).hexdigest(), manifest['volume_sha256'])
        before, after = options(SOURCE/'case.cfg'), options(ROOT/'probe/case.cfg')
        self.assertEqual({k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}, {'ITER','OUTPUT_FILES'})
        self.assertEqual(len(read_history(ROOT/'probe/history.csv')), 1)
        for result in saved['residuals'].values():
            self.assertLess(abs(result['export_minus_history_log10_rms']), 1e-6)
            self.assertTrue(all(p['incident_min_corner_quality'] > 0 for p in result['top_points']))
        self.assertFalse(saved['aerodynamic_validated'])
        self.assertFalse(saved['actual_design_eligible'])
