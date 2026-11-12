import unittest
from aero.su2_continuation_report import changed_options


class RunControlTests(unittest.TestCase):
    def test_longer_cap_is_explicit_but_numerics_changes_are_rejected(self):
        old={'ITER':'1001','CFL_NUMBER':'1','SOLVER':'RANS','RESTART_SOL':'YES'}
        new={**old,'ITER':'2001'}
        self.assertEqual(changed_options(old,new),{'ITER':{'old':'1001','new':'2001'}})
        with self.assertRaises(ValueError):changed_options(old,{**new,'CFL_NUMBER':'40'})
        with self.assertRaises(ValueError):changed_options(old,{**new,'SOLVER':'EULER'})

    def test_invalid_iteration_caps_are_not_treated_as_safe_changes(self):
        for value in ['0','-2','2001.5',None]:
            with self.assertRaises(ValueError):changed_options({'ITER':'1001'},{'ITER':value})
