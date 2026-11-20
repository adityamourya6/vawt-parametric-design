import unittest

from aero.e387_inner_tolerance import compare


class InnerToleranceTests(unittest.TestCase):
    def setUp(self):
        self.rows = [{"CL": i*.01, "CD": .1-i*.001, "CMz": .01+i*.001,
                      "rms[Rho]": -8., "rms[LM_1]": -5., "rms[LM_2]": -2.}
                     for i in range(10)]

    def test_identical_histories(self):
        self.assertTrue(compare(self.rows, self.rows)["inside_insensitivity_thresholds"])

    def test_different_force_and_residual_each_detected(self):
        for key, delta in (("CD", .002), ("rms[LM_2]", .1)):
            changed = [dict(v) for v in self.rows]
            changed[-1][key] += delta
            self.assertFalse(compare(self.rows, changed)["inside_insensitivity_thresholds"])
