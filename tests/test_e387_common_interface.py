import unittest
import numpy as np

from aero.e387_common_interface import partition


class CommonEdgeCutTests(unittest.TestCase):
    def setUp(self):
        self.points = np.array([(x, y) for y in (0, 1) for x in range(4)], float)
        self.cells = [[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6]]
        self.box = [.45, .55, .45, .55]

    def test_shared_edges_separate_distant_ring(self):
        r = partition(self.points, self.cells, self.points, self.cells, self.box, 3)
        self.assertEqual(r["required_donor_cells"], 2)
        self.assertTrue(r["can_preserve_entire_peak_ring_with_existing_edge_cut"])

    def test_same_boundary_with_distinct_interior_forces_connected_domain(self):
        points = np.vstack([self.points, [1.6, .63]])
        outline = [0, 1, 2, 3, 7, 6, 5, 4]
        fan = [[a, b, 8] for a, b in zip(outline, outline[1:] + outline[:1])]
        r = partition(points, fan, self.points, self.cells, self.box, 3)
        self.assertEqual(r["required_donor_cells"], 6)
        self.assertEqual(r["peak_ring_cells_forced_into_donor_region"], r["peak_ring_cells"])
