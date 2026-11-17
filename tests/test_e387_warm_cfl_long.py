import tempfile
from pathlib import Path
import unittest
from aero.e387_nearwall_audit import SOURCE
from aero.e387_warm_cfl_long import configuration
from aero.su2_continuation_report import options


class LongCFLConfigurationTests(unittest.TestCase):
    def test_only_registered_budget_and_flow_cfl_change(self):
        before=options(SOURCE/'case.cfg')
        with tempfile.TemporaryDirectory() as directory:
            for cfl in [2.0,5.0]:
                path=Path(directory)/'case.cfg';path.write_text(configuration((SOURCE/'case.cfg').read_text(),cfl))
                after=options(path)
                self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},
                                 {'ITER'} if cfl==2.0 else {'ITER','CFL_NUMBER'})
                self.assertEqual(after['ITER'],'301');self.assertEqual(after['CFL_NUMBER'],str(cfl))
                self.assertEqual(after['OUTPUT_WRT_FREQ'],'100')
                self.assertEqual(after['WRT_RESTART_OVERWRITE'],'NO');self.assertEqual(after['WRT_SURFACE_OVERWRITE'],'NO')

    def test_undeclared_case_and_ambiguous_input_are_rejected(self):
        text=(SOURCE/'case.cfg').read_text()
        with self.assertRaises(ValueError):configuration(text,10.0)
        with self.assertRaises(ValueError):configuration(text+'\nCFL_NUMBER= 5\n',5.0)
        with self.assertRaises(ValueError):configuration('CFL_NUMBER= 2\n',2.0)
