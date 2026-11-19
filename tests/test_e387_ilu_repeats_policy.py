import unittest
from aero.e387_ilu_repeats import timing_decision,ORDERS


class RepeatPolicyTests(unittest.TestCase):
    def test_cost_uses_paired_runtime_without_iteration_gate(self):
        pairs=[{'valid':True,'lu_seconds':100,'ilu_seconds':v} for v in [70,79,90]]
        r=timing_decision(pairs)
        self.assertTrue(r['repeat_timing_screen_passed']);self.assertAlmostEqual(r['median_paired_ratio'],.79)
        self.assertEqual(ORDERS,[['lu_sgs','ilu0'],['ilu0','lu_sgs'],['lu_sgs','ilu0']])

    def test_fast_median_cannot_hide_slow_pair_or_failed_numerics(self):
        p=[{'valid':True,'lu_seconds':100,'ilu_seconds':v} for v in [50,60,101]]
        self.assertFalse(timing_decision(p)['repeat_timing_screen_passed'])
        p[-1]['ilu_seconds']=70;p[-1]['valid']=False
        self.assertFalse(timing_decision(p)['repeat_timing_screen_passed'])
        self.assertFalse(timing_decision(p[:2])['repeat_timing_screen_passed'])

    def test_small_consistent_gain_does_not_meet_materiality(self):
        p=[{'valid':True,'lu_seconds':100,'ilu_seconds':v} for v in [85,86,87]]
        self.assertFalse(timing_decision(p)['repeat_timing_screen_passed'])

    def test_invalid_timings_cannot_produce_success(self):
        for value in [0,float('inf'),float('nan')]:
            p=[{'valid':True,'lu_seconds':100,'ilu_seconds':50} for _ in range(3)]
            p[0]['lu_seconds']=value
            self.assertFalse(timing_decision(p)['repeat_timing_screen_passed'])
