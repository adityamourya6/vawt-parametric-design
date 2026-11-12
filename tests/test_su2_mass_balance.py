import unittest
import numpy as np
from aero.su2_mass_balance import boundary_flux


class MassBalanceTests(unittest.TestCase):
    def setUp(self):
        self.points=np.array([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],dtype=float)
        self.edges=np.array([[0,1],[1,2],[2,3],[3,0]])

    def test_uniform_flow_closes_independent_of_edge_order_and_scale(self):
        momentum=np.tile([2.,0,0],(4,1))
        for edges in [self.edges,self.edges[::-1,::-1]]:
            result=boundary_flux(self.points,edges,momentum)
            self.assertAlmostEqual(result['inflow_in_input_momentum_units'],4.)
            self.assertAlmostEqual(result['relative_mass_imbalance'],0.)
        momentum[2,0]=3
        a=boundary_flux(self.points,self.edges,momentum)
        b=boundary_flux(self.points,self.edges,momentum*17)
        self.assertGreater(a['relative_mass_imbalance'],0)
        self.assertAlmostEqual(a['relative_mass_imbalance'],b['relative_mass_imbalance'])
        self.assertFalse(a['mass_balance_accepted'])

    def test_open_ring_and_zero_throughflow_are_rejected(self):
        with self.assertRaises(ValueError):boundary_flux(self.points,self.edges[:-1],self.points)
        with self.assertRaises(ValueError):boundary_flux(self.points,self.edges,np.zeros_like(self.points))
        p=self.points.copy();p[0,2]=1
        with self.assertRaises(ValueError):boundary_flux(p,self.edges,np.tile([1.,0,0],(4,1)))
