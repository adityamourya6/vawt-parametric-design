import json
from pathlib import Path
import unittest
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options

ROOT=Path('output/su2_linear_effort/20261115/high_cfl_cap40')
BASE=Path('output/su2_linear_effort/20261115/fixed_step_cap20/cfl100')


class CapFollowupTests(unittest.TestCase):
    def test_prefix_comparison_honors_matched_state_and_one_solver_change(self):
        a=options(BASE/'case.cfg'); b=options(ROOT/'cap40/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},
                         {'ITER','LINEAR_SOLVER_ITER'})
        report=json.loads((ROOT/'comparison.json').read_text())
        run=json.loads((ROOT/'cap40/run.json').read_text())
        for name,digest in run['input_sha256'].items():
            self.assertEqual(binary_hash(ROOT/'cap40'/name),digest)
        old=json.loads((BASE/'run.json').read_text())
        self.assertEqual(run['input_sha256']['restart_input.dat'],old['input_sha256']['restart_input.dat'])
        rows=read_history(ROOT/'cap40/history.csv');prior=read_history(BASE/'history.csv')[:21]
        self.assertEqual(len(rows),21)
        self.assertEqual(report['flow_linear_target_miss_count'],sum(r['LinSolRes']>-6 for r in rows))
        for key,value in report['prefix_max_force_abs_difference'].items():
            self.assertEqual(value,max(abs(x[key]-y[key]) for x,y in zip(rows,prior)))
        self.assertFalse(report['aerodynamic_validated'])
