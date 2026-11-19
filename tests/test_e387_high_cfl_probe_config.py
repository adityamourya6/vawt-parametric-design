from pathlib import Path
import tempfile
import unittest
from aero.e387_high_cfl_probe import SOURCE,configuration
from aero.su2_continuation_report import options


class HighCFLConfigTests(unittest.TestCase):
    def test_common_cap_and_sole_paired_cfl_change(self):
        text=(SOURCE/'case.cfg').read_text();before=options(SOURCE/'case.cfg');pair=[]
        with tempfile.TemporaryDirectory() as d:
            for cfl in [20.,200.]:
                p=Path(d)/'case.cfg';p.write_text(configuration(text,cfl));after=options(p);pair.append(after)
                expected={'ITER','OUTPUT_WRT_FREQ','RESTART_SOL','LINEAR_SOLVER_ITER'}|({'CFL_NUMBER'} if cfl==200 else set())
                self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},expected)
                self.assertEqual(after['LINEAR_SOLVER_ERROR'],'1E-6');self.assertEqual(after['LINEAR_SOLVER_ITER'],'200')
                self.assertEqual(after['LINEAR_SOLVER_PREC'],'LU_SGS');self.assertEqual(after['CFL_ADAPT'],'NO')
            a,b=pair;self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},{'CFL_NUMBER'})

    def test_reject_unregistered_cfl_and_ambiguous_settings(self):
        text=(SOURCE/'case.cfg').read_text()
        with self.assertRaises(ValueError):configuration(text,2000.)
        with self.assertRaises(ValueError):configuration(text+'\nLINEAR_SOLVER_ITER= 200\n',200.)
