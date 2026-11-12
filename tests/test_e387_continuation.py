import json
from pathlib import Path
import unittest
import numpy as np
from aero.su2_backend import read_history,binary_hash
from aero.su2_continuation_report import options

PREVIOUS=Path('output/su2_convergence/20261111/sst_lm_1001')
CURRENT=Path('output/su2_continuation/20261111/sst_lm_block2')


class ContinuedRunTests(unittest.TestCase):
    def test_restart_identity_and_unchanged_physics(self):
        a=options(PREVIOUS/'case.cfg');b=options(CURRENT/'case.cfg')
        changed={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
        self.assertEqual(changed,{'RESTART_SOL','SOLUTION_FILENAME'})
        self.assertEqual(binary_hash(PREVIOUS/'restart_flow.dat'),binary_hash(CURRENT/'restart_input.dat'))
        self.assertEqual(binary_hash(PREVIOUS/'ogrid_e387.su2'),binary_hash(CURRENT/'ogrid_e387.su2'))
        old=read_history(PREVIOUS/'history.csv');new=read_history(CURRENT/'history.csv')
        self.assertLess(abs(new[0]['CL']-old[-1]['CL']),1e-4)
        self.assertLess(abs(new[0]['CD']-old[-1]['CD']),1e-5)

    def test_stitched_history_has_no_missing_or_duplicate_global_indices(self):
        local=read_history(CURRENT/'history.csv');joined=read_history(CURRENT/'stitched_history.csv')
        self.assertEqual(len(local),1001);self.assertEqual(len(joined),2002)
        np.testing.assert_array_equal([r['Inner_Iter'] for r in joined],np.arange(2002))
        np.testing.assert_allclose([r['CL'] for r in joined[1001:]],[r['CL'] for r in local],atol=0,rtol=0)
        self.assertEqual(local[0]['Inner_Iter'],0)
        result=json.loads((CURRENT/'continuation.json').read_text())
        self.assertEqual(result['iteration_offset'],1001)
        self.assertFalse(result['aerodynamic_validated'])
