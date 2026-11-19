import unittest
import numpy as np
from aero.e387_wall_force_replay import SOURCE,configuration
from aero.e387_scalar_limiter_probe import options_text
from aero.e387_nearwall_audit import boundary_geometry,coefficients


class WallForceReplayTests(unittest.TestCase):
    def test_replay_changes_only_budget_and_output_cadence(self):
        text=(SOURCE/'case.cfg').read_text();a=options_text(text);b=options_text(configuration(text))
        self.assertEqual({k for k in a if a[k]!=b[k]},{'ITER','OUTPUT_WRT_FREQ'})
        self.assertEqual(b['ITER'],'4');self.assertEqual(b['OUTPUT_WRT_FREQ'],'1')
        amended=options_text(configuration(text,5));self.assertEqual(amended['ITER'],'5')
        self.assertEqual({k for k in a if a[k]!=amended[k]},{'ITER','OUTPUT_WRT_FREQ'})
        with self.assertRaises(ValueError):configuration(text+'\nITER= 10\n')

    def test_constant_pressure_cancels_and_linear_pressure_force_has_correct_sign(self):
        poly=np.array([[0,0],[1,0],[1,1],[0,1]],float)
        for p in [poly,poly[::-1]]:
            normal,_,_=boundary_geometry(p)
            uniform=coefficients(p,-normal,0,[.5,.5],1)
            self.assertAlmostEqual(uniform['CD'],0);self.assertAlmostEqual(uniform['CL'],0)
            linear=coefficients(p,-p[:,0,None]*normal,0,[.5,.5],1)
            self.assertAlmostEqual(linear['CD'],-1);self.assertAlmostEqual(linear['CMz'],0)
