from pathlib import Path
import unittest
from aero.e387_scalar_limiter_probe import SOURCE,configuration,options_text,progress


class ScalarLimiterProbeTests(unittest.TestCase):
    def test_only_declared_scalar_option_changes_between_branches(self):
        source=(SOURCE/'case.cfg').read_text()
        a=options_text(configuration(source,'NONE'));b=options_text(configuration(source,'VENKATAKRISHNAN'))
        self.assertEqual({k for k in a if a[k]!=b[k]},{'SLOPE_LIMITER_TURB'})
        for key in ['MUSCL_FLOW','SLOPE_LIMITER_FLOW','MUSCL_TURB','CFL_NUMBER','LINEAR_SOLVER_ERROR','LINEAR_SOLVER_ITER']:
            self.assertEqual(a[key],options_text(source)[key])
        self.assertEqual(a['ITER'],'10');self.assertEqual(a['OUTPUT_WRT_FREQ'],'10')
        with self.assertRaises(ValueError):configuration(source+'\nMUSCL_TURB= YES\n','NONE')
        with self.assertRaises(ValueError):configuration(source,'NONE_OTHER')

    def test_progress_cannot_pass_by_helping_transition_while_harming_density(self):
        control=[{'rms[Rho]':-8.,'rms[LM_1]':-6.,'rms[LM_2]':-2.} for _ in range(10)]
        good=[{'rms[Rho]':-8.,'rms[LM_1]':-6.,'rms[LM_2]':-2.25} for _ in range(10)]
        self.assertTrue(progress(control,good)['prospective_progress_screen_passed'])
        bad=[dict(row,**{'rms[Rho]':-7.9}) for row in good]
        self.assertFalse(progress(control,bad)['prospective_progress_screen_passed'])
        with self.assertRaises(ValueError):progress(control[:9],good)
