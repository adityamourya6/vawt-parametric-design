import json
from pathlib import Path
import unittest

from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options

ROOT=Path('output/su2_linear_effort/20261115/fixed25')


class LinearEffortTests(unittest.TestCase):
    def test_pair_has_one_numerical_difference_and_identical_inputs(self):
        a=options(ROOT/'cap5/case.cfg'); b=options(ROOT/'cap10/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},
                         {'LINEAR_SOLVER_ITER'})
        spec=json.loads((ROOT/'experiment.json').read_text())
        for cap in (5,10):
            folder=ROOT/f'cap{cap}'
            run=json.loads((folder/'run.json').read_text())
            self.assertEqual(run['status'],'batch_completed')
            self.assertEqual(run['input_sha256']['restart_input.dat'],spec['source_restart_sha256'])
            for name,digest in run['input_sha256'].items():
                self.assertEqual(binary_hash(folder/name),digest)
            rows=read_history(folder/'history.csv')
            self.assertEqual(len(rows),101)
            self.assertTrue(all(r['Avg CFL']==25.393 for r in rows))
            for key in ('Linear_Solver_Iterations','LinSolIterTurb','LinSolIterTrans',
                        'LinSolRes','LinSolResTurb','LinSolResTrans'):
                self.assertTrue(all(key in r for r in rows))
