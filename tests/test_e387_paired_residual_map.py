import unittest
import numpy as np

from aero.e387_paired_residual_map import spatial_masks
from aero.e387_hybrid_residuals import residual_summary


class PairedResidualMapTests(unittest.TestCase):
    def test_disjoint_regions_and_weighted_energy(self):
        xy = np.array([[1, .005], [1, -.005], [2, 0], [0, 0]])
        masks = spatial_masks(xy, [.998, 1.005, .003, .009])
        np.testing.assert_array_equal(np.sum(list(masks.values()), axis=0), np.ones(4))
        values = np.array([-3., 2., 1., 0.])
        stats = residual_summary(values, np.log10(np.sqrt(14 / 4)), masks)
        for name, expected in zip(masks, (9/14, 4/14, 1/14, 0.)):
            self.assertAlmostEqual(stats["regions"][name]["squared_residual_share"], expected)

    def test_reject_history_from_different_update(self):
        with self.assertRaises(ValueError):
            residual_summary(np.ones(4), -2., {"all": np.ones(4, dtype=bool)})
