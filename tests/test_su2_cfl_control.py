import unittest
from aero.su2_cfl_sensitivity import validate_pair


class CFLControlTests(unittest.TestCase):
    def test_only_declared_adaptation_toggle_is_allowed(self):
        a={'CFL_ADAPT':'YES','CFL_NUMBER':'1','SOLVER':'RANS','ITER':'301'}
        b={**a,'CFL_ADAPT':'NO'}
        validate_pair(a,b)
        for invalid in [{**b,'CFL_NUMBER':'40'},{**b,'SOLVER':'EULER'},{**b,'ITER':'501'},a]:
            with self.assertRaises(ValueError):validate_pair(a,invalid)
        with self.assertRaises(ValueError):validate_pair(b,a)
