import json
from pathlib import Path
import unittest

from aero.su2_backend import binary_hash, read_history
from aero.su2_convergence import assess
from aero.su2_continuation_report import options

ROOT=Path('output/su2_linear_effort/20261115/gradient_wls')
CONTROL=Path('output/su2_linear_effort/20261115/resolved_continuation/run')


class GradientSensitivityTests(unittest.TestCase):
    def test_only_gradient_changes_and_assessment_replays(self):
        a=options(CONTROL/'case.cfg');b=options(ROOT/'wls/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}, {'NUM_METHOD_GRAD'})
        self.assertEqual(b['NUM_METHOD_GRAD'],'WEIGHTED_LEAST_SQUARES')
        control=json.loads((CONTROL/'run.json').read_text())
        run=json.loads((ROOT/'wls/run.json').read_text())
        for name,digest in run['input_sha256'].items():
            self.assertEqual(binary_hash(ROOT/'wls'/name),digest)
        for name in ['restart_input.dat','ogrid_e387.su2']:
            self.assertEqual(run['input_sha256'][name],control['input_sha256'][name])
        rows=read_history(ROOT/'wls/history.csv')
        self.assertEqual(len(rows),301)
        result=json.loads((ROOT/'comparison.json').read_text())
        self.assertEqual(result['wls_screen'],assess(rows))
        for key,value in result['linear_target_misses'].items():
            self.assertEqual(value,sum(r[key]>-6 for r in rows))
        self.assertFalse(result['aerodynamic_validated'])
        self.assertIsNone(result['qualified_coefficients'])
