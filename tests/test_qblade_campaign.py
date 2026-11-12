import json
from pathlib import Path
import unittest
import numpy as np
from aero.qblade_downstream_audit import compatibility_replay


class CampaignTests(unittest.TestCase):
    def test_other_tsrs_complete_and_preserve_native_failures(self):
        root=Path('output/qblade_compatibility/20261111')
        for tsr in [2.5,3.]:
            result=compatibility_replay(tsr)
            saved=json.loads((root/f'tsr_{tsr:g}.json').read_text())
            np.testing.assert_allclose([c['disk_m_s'] for c in result['cells']],
                [c['disk_m_s'] for c in saved['replay']['cells']],atol=1e-12)
            self.assertEqual(result['status'],'completed_reference_experiment')
            cells=saved['replay']['cells']
            failed=[c for c in cells if c['native_iteration_limit']]
            self.assertEqual(len(failed),6)
            self.assertTrue(all(c['side']=='downstream' for c in failed))
            self.assertLess(max(abs(c['disk_error_m_s']) for c in cells if not c['native_iteration_limit']),.00035)
            self.assertGreater(max(abs(c['disk_error_m_s']) for c in failed),.1)
            for c in cells:
                if c['status']=='residual_root':self.assertLess(abs(c['residual']),1e-8)
            self.assertFalse(saved['comparison']['benchmark_validation_passed'])

    def test_input_validation(self):
        for tsr in [0,-1,float('nan')]:
            with self.assertRaises(ValueError):compatibility_replay(tsr)
        for count in [7,73,72.]:
            with self.assertRaises(ValueError):compatibility_replay(2,count)
