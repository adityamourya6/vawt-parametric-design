import unittest
import numpy as np
from aero.e387_fan_gradation import adjacent_area_ratios,boundary_match
from aero.e387_boundary_mesh import campaign


class FanGradationTests(unittest.TestCase):
    def test_shared_edge_area_ratio_uses_actual_parent_cells(self):
        p=np.array([[0,0],[1,0],[3,0],[0,1],[1,1],[3,1]],float)
        r=adjacent_area_ratios(p,[[0,1,4,3],[1,2,5,4]],[.9,1.1,.4,.6])
        self.assertEqual(r['shared_edges'],1);self.assertAlmostEqual(r['maximum'],2)

    def test_boundary_comparison_accepts_reordering_and_detects_shape_change(self):
        p=np.array([[0,0],[1,0],[1,1],[0,1]],float)
        r=boundary_match(p,p[::-1]);self.assertTrue(r['one_to_one']);self.assertEqual(r['maximum_distance'],0)
        q=p.copy();q[0,0]+=.01;self.assertGreater(boundary_match(p,q)['maximum_distance'],1e-12)
        self.assertFalse(boundary_match(p,q[:3])['same_count'])

    def test_invalid_fan_count_rejected_before_filesystem_mutation(self):
        for value in [0,-1,True,7.5]:
            with self.assertRaises(ValueError):campaign('unused-invalid-fan-destination',fan_elements_per_pi=value)
