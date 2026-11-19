import unittest

import numpy as np

from aero.e387_mesh_replay import compare


class MeshReplayTests(unittest.TestCase):
    def setUp(self):
        self.p = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=float)
        self.mesh = self.p, [[0, 1, 2, 3]], {"wall": [[0, 1]]}

    def test_renumbering_and_cyclic_shift(self):
        replay = self.p[::-1], [[1, 0, 3, 2]], {"wall": [[3, 2]]}
        self.assertTrue(compare(self.mesh, replay, 1e-14)["equivalent"])

    def test_winding_crossed_quad_and_duplicate_cell(self):
        for cells in ([[3, 2, 1, 0]], [[0, 2, 1, 3]], [[0, 1, 2, 3]] * 2):
            self.assertFalse(compare(self.mesh, (self.p, cells, self.mesh[2]), 1e-14)["equivalent"])

    def test_marker_name_direction_and_multiplicity(self):
        for markers in ({"far": [[0, 1]]}, {"wall": [[1, 0]]}, {"wall": [[0, 1]] * 2}):
            self.assertFalse(compare(self.mesh, (self.p, self.mesh[1], markers), 1e-14)["equivalent"])

    def test_position_tolerance_and_duplicate_nodes(self):
        for xy in ((1e-6, 0), (1, 0)):
            q = self.p.copy()
            q[0] = xy
            self.assertFalse(compare(self.mesh, (q, *self.mesh[1:]), 1e-14)["equivalent"])
