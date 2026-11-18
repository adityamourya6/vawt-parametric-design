import tempfile
from pathlib import Path
import unittest
from aero.e387_scalar4_probe import SOURCE,configuration
from aero.su2_continuation_report import options


class ScalarConfigurationTests(unittest.TestCase):
    def test_only_registered_budget_and_shared_scalar_factor_change(self):
        before=options(SOURCE/'case.cfg')
        with tempfile.TemporaryDirectory() as directory:
            for factor in [1.,4.]:
                p=Path(directory)/'case.cfg';p.write_text(configuration((SOURCE/'case.cfg').read_text(),factor));after=options(p)
                self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},
                                 {'ITER'} if factor==1 else {'ITER','CFL_REDUCTION_TURB'})
                self.assertEqual(after['ITER'],'20');self.assertEqual(after['CFL_NUMBER'],'2.0')
                self.assertEqual(after['CFL_REDUCTION_TURB'],str(factor))

    def test_unregistered_or_ambiguous_scalar_setting_rejected(self):
        text=(SOURCE/'case.cfg').read_text()
        with self.assertRaises(ValueError):configuration(text,8.)
        with self.assertRaises(ValueError):configuration(text+'\nCFL_REDUCTION_TURB= 4\n',4.)
