import unittest
import numpy as np
from aero.e387_late_state_regions import regions


class LateRegionTests(unittest.TestCase):
    def test_partition_includes_strict_box_boundaries_without_overlap(self):
        p=np.array([[0.,0.],[-1,0],[2,0],[0,1],[-.2,0],[1.2,0],[0,.25]])
        masks=regions(p)
        self.assertEqual({k:int(v.sum()) for k,v in masks.items()},
                         {'near_airfoil':1,'upstream':1,'downstream':1,'other':4})
        np.testing.assert_array_equal(np.sum(list(masks.values()),axis=0),np.ones(len(p)))

    def test_empty_diagnostic_region_is_rejected(self):
        with self.assertRaises(ValueError):regions(np.array([[0.,0.],[.5,.1]]))
