import unittest

import numpy as np

from aero import ordering_test as ot
from aero import profile_polars as pp


class OrderingMetricTests(unittest.TestCase):
    def test_concordance_ignores_unseparable_pairs(self):
        ref = {'a': .30, 'b': .20, 'c': .19}
        c, n = ot.concordance(ref, {'a': .1, 'b': .3, 'c': .5})
        self.assertEqual(n, 2)          # a-b and a-c separable, b-c tied
        self.assertEqual(c, 0.)
        c, n = ot.concordance(ref, {'a': .5, 'b': .2, 'c': .3})
        self.assertEqual(c, 1.)
        self.assertEqual(ot.concordance({'a': .2, 'b': .21}, {'a': 1, 'b': 0}), (None, 0))

    def test_best_allows_ties(self):
        ref = {'a': .30, 'b': .29, 'c': .10}
        self.assertTrue(ot.best_ok(ref, {'a': 0, 'b': 1, 'c': 0}))
        self.assertFalse(ot.best_ok(ref, {'a': 0, 'b': 0, 'c': 1}))

    def test_case_spec_consistency(self):
        s = ot.case_spec('doe1105base', 1.5)
        self.assertAlmostEqual(s['tsr_qc']/s['tsr_ref'], s['r_qc_chords']/s['r_ref_chords'])
        self.assertGreater(s['reynolds_omegaRc'], 3e4)
        self.assertLess(s['reynolds_omegaRc'], 1e5)


class HybridPolarTests(unittest.TestCase):
    def test_stall_angles_rise_with_reynolds(self):
        ref = pp.sheldahl()
        angles = [pp.stall_angle(ref, re) for re in (4e4, 8e4, 1.6e5, 3.6e5)]
        self.assertEqual(angles, sorted(angles))
        self.assertTrue(5 <= angles[0] <= 8 and 11 <= angles[-1] <= 13)

    def test_hybrid_continuous_and_uses_sheldahl_deep_stall(self):
        ref = pp.sheldahl()
        rows = [{'alpha': a, 'cl': .1*a, 'cd': .015+2e-4*a*a, 'cm': 0.} for a in np.arange(-20, 20.5, .5)]
        (al, cl, cd, cm), a_s = pp.hybrid_table(rows, 8e4, ref)
        i = int(np.argmin(abs(al-a_s)))
        self.assertAlmostEqual(cl[i], .1*al[i], places=6)          # XFOIL inside
        self.assertLess(abs(cl[i+1]-cl[i]), .1)                     # continuous across stall
        for x in (35., 90., 150., -60.):
            j = int(np.argmin(abs(al-x)))
            self.assertAlmostEqual(cl[j], ref.lookup(x, 8e4)['cl'], places=9)
            self.assertAlmostEqual(cd[j], ref.lookup(x, 8e4)['cd'], places=9)

    def test_hybrid_rejects_gappy_attached_range(self):
        rows = [{'alpha': a, 'cl': .1*a, 'cd': .02, 'cm': 0.} for a in (-10, -5, 5, 10)]
        table, _ = pp.hybrid_table(rows, 8e4)
        self.assertIsNone(table)


if __name__ == '__main__':
    unittest.main()
