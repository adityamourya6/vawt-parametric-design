import json
from pathlib import Path
import unittest
from aero.su2_backend import binary_hash,read_history
from aero.su2_continuation_report import options

ROOT=Path('output/su2_linear_effort/20261115/fixed_step_cap20')


class FixedStepTests(unittest.TestCase):
    def test_single_control_pair_and_recorded_linear_target_counts(self):
        a=options(ROOT/'cfl25/case.cfg');b=options(ROOT/'cfl100/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}, {'CFL_NUMBER'})
        spec=json.loads((ROOT/'experiment.json').read_text())
        report=json.loads((ROOT/'comparison.json').read_text())
        for label,cfl in [('cfl25',25.393),('cfl100',100.0)]:
            folder=ROOT/label
            run=json.loads((folder/'run.json').read_text())
            for name,digest in run['input_sha256'].items():
                self.assertEqual(binary_hash(folder/name),digest)
            self.assertEqual(run['input_sha256']['restart_input.dat'],spec['source_restart_sha256'])
            rows=read_history(folder/'history.csv')
            self.assertEqual(len(rows),101)
            self.assertTrue(all(r['Avg CFL']==cfl for r in rows))
            self.assertEqual(report['results'][label]['flow_linear_target_miss_count'],
                             sum(r['LinSolRes']>-6 for r in rows))
            self.assertFalse(report['aerodynamic_validated'])
