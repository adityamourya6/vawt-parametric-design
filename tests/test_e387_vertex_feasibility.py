import unittest
import numpy as np

from aero.e387_vertex_feasibility import area, displace


class VertexAreaTests(unittest.TestCase):
    def test_area_is_affine_for_one_movable_vertex(self):
        points = np.array([[0., 0.], [3., 0.], [1., 1.]])
        a = area(points)
        points[2] += [.5, .25]
        b = area(points)
        points[2] += [.5, .25]
        self.assertAlmostEqual(area(points), 2 * b - a)

    def test_analytic_unit_solution_on_regular_star(self):
        # Four equal area triangles and four exterior neighbors of equal area.
        points = np.array([[0., 0.], [1, 0], [0, 1], [-1, 0], [0, -1],
                           [1, 1], [-1, 1], [-1, -1], [1, -1]])
        cells = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1],
                 [2, 1, 5], [3, 2, 6], [4, 3, 7], [1, 4, 8]]
        moved, result = displace(points, cells, 0, 1.)
        self.assertEqual(result["verified_local_peak"], 1.)
        self.assertEqual(result["affected_edges"], 8)
        np.testing.assert_array_equal(moved, points)

    def test_one_vertex_can_repair_distorted_star(self):
        points = np.array([[.75, .1], [1, 0], [0, 1], [-1, 0], [0, -1],
                           [1, 1], [-1, 1], [-1, -1], [1, -1]])
        cells = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1],
                 [2, 1, 5], [3, 2, 6], [4, 3, 7], [1, 4, 8]]
        moved, result = displace(points, cells, 0, 1.)
        self.assertGreater(result["original_local_peak"], 4)
        self.assertAlmostEqual(result["verified_local_peak"], 1.)
        np.testing.assert_allclose(moved[0], [0, 0], atol=1e-12)
