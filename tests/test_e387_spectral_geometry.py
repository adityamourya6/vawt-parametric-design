import unittest
import numpy as np
from aero.e387_spectral_reconstruction import dual_geometry,spectral_steps


class SpectralGeometryTests(unittest.TestCase):
    def test_right_triangle_has_known_median_areas_and_corner_spectrum(self):
        p=np.array([[0.,0.],[1.,0.],[0.,1.]])
        marker={'Farfield':np.array([[0,1],[1,2],[2,0]])}
        for cell in [[0,1,2],[2,1,0]]:
            e,n,b,a,_=dual_geometry(p,[cell],marker)
            np.testing.assert_allclose(a,1/6,rtol=1e-14)
            s=spectral_steps(e,n,b,a,np.zeros((3,2)),np.ones(3),np.ones(3),np.full(3,.001),np.zeros(3),np.full(3,2.))
            self.assertAlmostEqual(s['lambda_acoustic'][0],np.sqrt(5)/3+np.sqrt(.5))
            self.assertAlmostEqual(s['lambda_viscous'][0],(7/9)*.001*(4/3+1.4/.72))

    def test_unit_square_boundary_and_winding_have_known_spectral_sums(self):
        points=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
        markers={'Farfield':np.array([[0,1],[1,2],[2,3],[3,0]])}
        for cell in [[0,1,2,3],[3,2,1,0]]:
            e,n,b,area,g=dual_geometry(points,[cell],markers)
            np.testing.assert_allclose(area,.25,rtol=0,atol=1e-14)
            self.assertLess(g['maximum_relative_normal_closure'],1e-14)
            s=spectral_steps(e,n,b,area,np.zeros((4,2)),np.ones(4),np.ones(4),np.full(4,.001),np.zeros(4),np.full(4,2.))
            np.testing.assert_allclose(s['lambda_acoustic'],1+np.sqrt(.5),rtol=1e-14)
            np.testing.assert_allclose(s['lambda_advective'],0,atol=1e-14)
            np.testing.assert_allclose(s['lambda_viscous'],.001*(4/3+1.4/.72),rtol=1e-14)
            np.testing.assert_allclose(s['convective_dt'],.5/(1+np.sqrt(.5)),rtol=1e-14)

    def test_uniform_interior_node_has_known_advection_and_viscous_restrictions(self):
        p=np.array([[x,y] for y in range(3) for x in range(3)],float)
        cells=[[0,1,4,3],[1,2,5,4],[3,4,7,6],[4,5,8,7]]
        marker={'Farfield':np.array([[0,1],[1,2],[2,5],[5,8],[8,7],[7,6],[6,3],[3,0]])}
        e,n,b,a,_=dual_geometry(p,cells,marker)
        for viscosity in [.001,1.]:
            s=spectral_steps(e,n,b,a,np.tile([.2,.1],(9,1)),np.ones(9),np.ones(9),np.full(9,viscosity),np.zeros(9),np.full(9,2.))
            self.assertAlmostEqual(a[4],1);self.assertAlmostEqual(s['lambda_advective'][4],.6)
            self.assertAlmostEqual(s['lambda_acoustic'][4],4)
            self.assertAlmostEqual(s['convective_dt'][4],2/4.6)
            self.assertAlmostEqual(s['viscous_dt'][4],.5/(4*viscosity*(4/3+1.4/.72)))
            self.assertEqual(s['convective_dt'][4]<s['viscous_dt'][4],viscosity==.001)
