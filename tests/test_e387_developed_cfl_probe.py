import unittest
import numpy as np
from aero.e387_developed_cfl_probe import CONTROL,configuration,screens
from aero.e387_scalar_limiter_probe import options_text
from aero.e387_trailing_edge_audit import alternation


class DevelopedCflProbeTests(unittest.TestCase):
    def test_curved_monotone_history_can_have_nonzero_alternating_projection(self):
        y=np.exp(-np.arange(10)/3)
        self.assertTrue(np.all(np.diff(y)<0))
        self.assertGreater(alternation(y)['alternating_peak_to_peak'],1e-6)

    def test_candidate_changes_only_cfl_at_same_spatial_operator_and_budget(self):
        text=(CONTROL/'case.cfg').read_text();a=options_text(text);b=options_text(configuration(text))
        self.assertEqual({k for k in a if a[k]!=b[k]},{'CFL_NUMBER'})
        self.assertEqual(b['CFL_NUMBER'],'20.0');self.assertEqual(b['ITER'],'10')
        with self.assertRaises(ValueError):configuration(text+'\nCFL_NUMBER= 200.0\n')

    def test_damping_does_not_override_scalar_safeguards(self):
        n=np.arange(10)
        control=[{'rms[Rho]':-8+.01*i+.1*(-1.)**i,'CD':.02+.001*i+.002*(-1.)**i,
                  'rms[LM_1]':-6.,'rms[LM_2]':-2.} for i in n]
        candidate=[{'rms[Rho]':-8.2+.01*i+.025*(-1.)**i,'CD':.02+.001*i+.0005*(-1.)**i,
                    'rms[LM_1]':-6.,'rms[LM_2]':-2.} for i in n]
        good=screens(control,candidate)
        self.assertTrue(good['damping_screen_passed']);self.assertTrue(good['density_progress_screen_passed'])
        bad=[dict(v,**{'rms[LM_2]':-1.}) for v in candidate]
        self.assertTrue(screens(control,bad)['damping_screen_passed'])
        self.assertFalse(screens(control,bad)['residual_safeguards_passed'])
        with self.assertRaises(ValueError):screens(control,candidate[:9])
