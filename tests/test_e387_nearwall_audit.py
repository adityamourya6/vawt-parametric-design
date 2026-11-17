import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_nearwall_audit import boundary_geometry,coefficients,SOURCE
from aero.su2_backend import binary_hash

ROOT=Path('output/e387_nearwall_audit/20261117/state1409')


class NearWallAuditTests(unittest.TestCase):
    def test_closed_pressure_quadrature_has_known_force_and_moment_for_either_winding(self):
        square=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
        for poly in [square,square[::-1]]:
            normal,area,tangent=boundary_geometry(poly)
            np.testing.assert_allclose(normal.sum(axis=0),0,atol=1e-14)
            uniform=coefficients(poly,-normal,0,[0,0],1)
            self.assertAlmostEqual(uniform['CFx'],0);self.assertAlmostEqual(uniform['CFy'],0);self.assertAlmostEqual(uniform['CMz'],0)
            linear=coefficients(poly,-poly[:,0,None]*normal,0,[0,0],1)
            self.assertAlmostEqual(linear['CFx'],-1);self.assertAlmostEqual(linear['CFy'],0);self.assertAlmostEqual(linear['CMz'],.5)
            self.assertTrue(np.all(area>0));np.testing.assert_allclose(np.linalg.norm(tangent,axis=1),1)

    def test_archived_snapshot_references_and_station_checks_without_physical_promotion(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        for name,sha in r['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        self.assertTrue(all(r['source_preserved'].values()))
        self.assertEqual(r['native_wall_max_speed'],0);self.assertEqual(r['exported_wall_max_speed'],0)
        self.assertEqual(r['wall_nodes'],2354);self.assertLess(r['wall_to_export_max_distance'],1e-6)
        ref=r['reference'];self.assertAlmostEqual(ref['reynolds_from_nd_values'],ref['configured_reynolds'])
        self.assertAlmostEqual(ref['q_infinity_nd']*ref['reference_area'],ref['history_force_reference'])
        self.assertLess(ref['sutherland_wall_mu_max_relative_difference'],2e-6)
        self.assertTrue(all(abs(v)<1e-6 for v in r['pressure_minus_printed'].values()))
        samples=r['station_samples'];self.assertEqual(len(samples),10)
        self.assertEqual({s['side'] for s in samples},{'upper','lower'})
        for sample in samples:
            self.assertNotEqual(sample['wall_node'],sample['off_wall_node']);self.assertGreater(sample['normal_height'],0)
            self.assertTrue(np.isfinite(sample['one_sided_cf_estimate']));self.assertTrue(np.isfinite(sample['exported_tangent_cf']))
        self.assertFalse(r['aerodynamic_validated']);self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])
