import unittest
import numpy as np
from aero.metrics import mean_performance, periodic_mean


class MetricTests(unittest.TestCase):
    def test_signed_power_and_reference_identity(self):
        for q, omega, expected in [(2,3,6),(-2,-3,6),(2,-3,-6),(2,0,0)]:
            result = mean_performance(q,omega,5,1.2,2,.5,'explicit test reference')
            self.assertEqual(result['mean_power_W'], expected)
            self.assertAlmostEqual(result['cp_minus_signed_tsr_cq'],0.)

    def test_periodic_average_without_double_counted_endpoint(self):
        phase = np.arange(120)*2*np.pi/120
        self.assertAlmostEqual(periodic_mean(phase, 3+2*np.cos(3*phase)), 3.)
        self.assertAlmostEqual(periodic_mean([.1,.5,2,4],[7,7,7,7]), 7.)
        with self.assertRaises(ValueError): periodic_mean([0,1,2*np.pi],[1,2,1])
        with self.assertRaises(ValueError): periodic_mean([0,1,2],[1,np.nan,1])
        with self.assertRaises(ValueError): mean_performance(1,2,3,1,0,1,'bad area')
