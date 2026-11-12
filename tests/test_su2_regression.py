import unittest
from aero.su2_regression import ROOT,EXPECTED,KEYS
from aero.su2_backend import read_history


class RegressionTests(unittest.TestCase):
    def test_single_thread_matches_published_serial_values_at_exact_index(self):
        row=next(r for r in read_history(ROOT/'threads_1/history.csv') if r['Inner_Iter']==20)
        for key,expected in zip(KEYS,EXPECTED):self.assertAlmostEqual(row[key],expected,delta=1e-5)

    def test_two_threads_reproduce_mismatch_without_iteration_shifting(self):
        row=next(r for r in read_history(ROOT/'threads_2/history.csv') if r['Inner_Iter']==20)
        self.assertGreater(abs(row['rms[P]']-EXPECTED[0]),.1)
