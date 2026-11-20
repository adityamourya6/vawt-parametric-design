import unittest
import numpy as np

from aero.e387_fixed_exterior import area_derivatives, select_cavity
from aero.e387_vertex_feasibility import area


class FixedExteriorTests(unittest.TestCase):
    def test_mixed_cell_area_gradient(self):
        p = np.array([[0., 0.], [1., 0.], [1., 1.], [0., 1.], [2., .5]])
        polygons = [[0, 1, 2, 3], [1, 4, 2]]
        scales = np.array([.2, .5])
        a, j = area_derivatives(p, polygons, [1, 2], scales)
        for k in range(4):
            q = p.copy()
            q[[1, 2][k//2], k%2] += 1e-5 * scales[k//2]
            measured = np.array([area(q[c]) for c in polygons])
            np.testing.assert_allclose((measured-a)/1e-5, j.toarray()[:, k], atol=1e-10)

    def test_cavity_excludes_shared_rim_vertices(self):
        p = np.array([(x, y) for y in (.0005,.002,.004,.006,.009,.012,.015)
                      for x in (.99,.994,.996,1.,1.007,1.01,1.013)])
        cells = [[i, i+1, i+8, i+7] for i in range(42) if i%7 != 6]
        _, free, seam, parents, selected = select_cavity(p, cells)
        exterior = {n for i,c in enumerate(cells) if i not in selected for n in c}
        self.assertTrue(free)
        self.assertTrue(exterior.isdisjoint(free))
        self.assertTrue(set(np.asarray(seam).ravel()).isdisjoint(free))
        self.assertTrue(all(len(pair)==2 for pair in parents.values()))
