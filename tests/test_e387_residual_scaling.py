import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_residual_scaling import dual_areas, norms
from aero.su2_backend import binary_hash

ROOT=Path('output/e387_residual_scaling/20261116/endpoint402')


class ResidualScalingTests(unittest.TestCase):
    def test_median_partitions_and_winding(self):
        triangle=np.array([[0,0],[2,0],[0,1]],float)
        area,total=dual_areas(triangle,[[0,1,2]])
        np.testing.assert_allclose(area,1/3);self.assertEqual(total,1.)
        trapezoid=np.array([[0,0],[2,0],[1,1],[0,1]],float)
        for cell in [[0,1,2,3],[3,2,1,0]]:
            area,total=dual_areas(trapezoid,[cell])
            np.testing.assert_allclose(area,[7/16,7/16,5/16,5/16])
            self.assertEqual(total,1.5)
        with self.assertRaises(ValueError):dual_areas(trapezoid,[[0,1,2,3,0]])

    def test_constant_balance_density_and_region_weighting(self):
        area=np.array([1.,100.]);residual=2*area
        result=norms(residual,area,{'small':np.array([True,False])})
        self.assertEqual(result['per_area_point']['rms'],2.)
        self.assertEqual(result['per_area_area_weighted']['rms'],2.)
        self.assertEqual(result['per_area_point']['regions']['small'],.5)
        self.assertAlmostEqual(result['per_area_area_weighted']['regions']['small'],1/101)
        self.assertAlmostEqual(result['raw_point']['regions']['small'],1/10001)
        with self.assertRaises(ValueError):norms(residual,[0,1],{})

    def test_archive_and_partition_conservation(self):
        saved=json.loads((ROOT/'analysis.json').read_text())
        self.assertEqual(binary_hash(ROOT/'native_dual_areas.npy'),saved['native_dual_areas_sha256'])
        area=np.load(ROOT/'native_dual_areas.npy',allow_pickle=False)
        self.assertTrue(np.all(area>0));self.assertEqual(len(area),175775)
        self.assertAlmostEqual(area.sum()/saved['primal_area_sum'],1.,places=12)
        self.assertAlmostEqual(sum(saved['nodal_area_regions'].values()),1.,places=12)
        for field in saved['residuals'].values():
            for name in ['raw_point','per_area_point','per_area_area_weighted']:
                self.assertAlmostEqual(sum(field[name]['regions'].values()),1.,places=12)
        self.assertFalse(saved['aerodynamic_validated']);self.assertFalse(saved['actual_design_eligible'])
