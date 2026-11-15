import json
from pathlib import Path
import unittest
from aero.su2_backend import binary_hash,read_history
from aero.su2_convergence import assess
from aero.su2_continuation_report import changed_options,options

ROOT=Path('output/su2_linear_effort/20261115/resolved_continuation')
SOURCE=Path('output/su2_linear_effort/20261115/fixed_step_cap20/cfl25')


class ResolvedContinuationTests(unittest.TestCase):
    def test_immutable_continuation_screen_and_history_offsets(self):
        spec=json.loads((ROOT/'experiment.json').read_text())
        result=json.loads((ROOT/'assessment.json').read_text())
        rows=read_history(ROOT/'run/history.csv')
        self.assertEqual(len(rows),301)
        self.assertEqual(result['history_screen'],assess(rows))
        self.assertEqual(changed_options(options(SOURCE/'case.cfg'),options(ROOT/'run/case.cfg')),
                         {'ITER':{'old':'101','new':'301'}})
        self.assertEqual(binary_hash(SOURCE/'restart_flow.dat'),spec['checkpoint_sha256'])
        run=json.loads((ROOT/'run/run.json').read_text())
        for name,digest in run['input_sha256'].items():
            self.assertEqual(binary_hash(ROOT/'run'/name),digest)
        joined=read_history(ROOT/'fixed_series_history.csv')
        self.assertEqual(len(joined),402)
        self.assertEqual([r['Inner_Iter'] for r in joined],list(range(402)))
        for a,b in zip(joined[101:],rows):
            self.assertEqual(a['CD'],b['CD'])
        self.assertIsNone(result['qualified_coefficients'])
        self.assertFalse(result['actual_design_eligible'])
        self.assertEqual(result['flow_linear_target_miss_count'],sum(r['LinSolRes']>-6 for r in rows))
