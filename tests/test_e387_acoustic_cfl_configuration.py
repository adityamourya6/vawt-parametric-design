import tempfile
from pathlib import Path
import unittest
from aero.e387_acoustic_cfl_probe import SOURCE,configuration
from aero.su2_continuation_report import options


class AcousticCFLConfigurationTests(unittest.TestCase):
    def test_only_registered_flow_cfl_budget_and_output_request_change(self):
        before=options(SOURCE/'case.cfg');pair=[]
        with tempfile.TemporaryDirectory() as directory:
            for cfl in [2.,20.]:
                p=Path(directory)/'case.cfg';p.write_text(configuration((SOURCE/'case.cfg').read_text(),cfl));after=options(p);pair.append(after)
                expected={'ITER','OUTPUT_FILES'}|({'CFL_NUMBER'} if cfl==20 else set())
                self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},expected)
                self.assertEqual(after['ITER'],'10');self.assertEqual(after['LINEAR_SOLVER_ITER'],'80')
                self.assertEqual(after['LINEAR_SOLVER_ERROR'],'1E-6');self.assertEqual(after['CFL_REDUCTION_TURB'],'1.0')
            self.assertEqual({k for k in pair[0].keys()|pair[1].keys() if pair[0].get(k)!=pair[1].get(k)},{'CFL_NUMBER'})

    def test_undeclared_cfl_and_duplicate_parameter_rejected(self):
        text=(SOURCE/'case.cfg').read_text()
        with self.assertRaises(ValueError):configuration(text,100.)
        with self.assertRaises(ValueError):configuration(text+'\nCFL_NUMBER= 20\n',20.)
