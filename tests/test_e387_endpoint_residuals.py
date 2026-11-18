import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from aero.e387_endpoint_residuals import configuration,SOURCE
from aero.e387_hybrid_residuals import residual_summary
from aero.e387_residual_scaling import norms
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options

ROOT=Path('output/e387_endpoint_residuals/20261118/end1710')


class EndpointResidualTests(unittest.TestCase):
    def test_known_norms_distinguish_integrated_and_per_area_localization(self):
        masks={'a':np.array([True,False]),'b':np.array([False,True])}
        r=norms(np.array([1.,3.]),np.array([1.,3.]),masks)
        self.assertAlmostEqual(r['raw_point']['rms'],np.sqrt(5))
        self.assertAlmostEqual(r['raw_point']['regions']['b'],.9)
        self.assertAlmostEqual(r['per_area_point']['rms'],1)
        self.assertAlmostEqual(r['per_area_point']['regions']['b'],.5)
        self.assertAlmostEqual(r['per_area_area_weighted']['rms'],1)
        self.assertAlmostEqual(r['per_area_area_weighted']['regions']['b'],.75)
        with self.assertRaises(ValueError):residual_summary(np.array([1.,3.]),0,masks)

    def test_configuration_changes_only_output_request(self):
        before=options(SOURCE/'cfl2/case.cfg')
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'case.cfg';p.write_text(configuration((SOURCE/'cfl2/case.cfg').read_text()))
            after=options(p)
            self.assertEqual({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)},{'OUTPUT_FILES'})

    def test_all_six_raw_export_norms_match_history_without_release(self):
        r=json.loads((ROOT/'analysis.json').read_text());spec=json.loads((ROOT/'experiment.json').read_text())
        self.assertTrue(r['all_raw_history_matches'])
        for label,c in r['cases'].items():
            self.assertEqual(c['points'],175775);self.assertEqual(sum(c['region_counts'].values()),175775)
            for v in c['residuals'].values():
                self.assertTrue(v['raw_history_match']);self.assertLess(abs(v['raw']['export_minus_history_log10_rms']),1e-6)
                for d in v['alternative_norms'].values():self.assertAlmostEqual(sum(d['regions'].values()),1)
            for name,sha in spec['source_sha256'][label].items():self.assertEqual(binary_hash(SOURCE/label/name),sha)
        self.assertIsNone(r['qualified_coefficients']);self.assertFalse(r['aerodynamic_validated']);self.assertFalse(r['actual_design_eligible'])
