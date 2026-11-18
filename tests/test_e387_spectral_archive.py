import json
from pathlib import Path
import unittest
import numpy as np
from aero.su2_backend import binary_hash

ROOT=Path('output/e387_spectral_reconstruction/20261118/verified1733')


class SpectralArchiveTests(unittest.TestCase):
    def test_sources_geometry_and_spectral_archive_are_preserved(self):
        r=json.loads((ROOT/'analysis.json').read_text());source=Path(r['source'])
        for name,sha in r['source_sha256'].items():self.assertEqual(binary_hash(source/name),sha)
        self.assertTrue(all(r['source_preserved'].values()))
        self.assertEqual(binary_hash(ROOT/'spectral_fields.npz'),r['spectral_fields_sha256'])
        self.assertEqual(binary_hash(ROOT/'source_audit.json'),r['source_audit_sha256'])
        self.assertLess(r['geometry']['maximum_relative_normal_closure'],1e-9)
        self.assertEqual(r['point_count'],175775)

    def test_runtime_agreement_and_reported_branch_classification(self):
        r=json.loads((ROOT/'analysis.json').read_text());f=np.load(ROOT/'spectral_fields.npz',allow_pickle=False)
        expected=np.minimum(f['convective_dt'],f['viscous_dt'])
        error=abs(expected/f['runtime_dt']-1)
        np.testing.assert_allclose(error,f['relative_error'],rtol=0,atol=1e-14)
        self.assertTrue(r['runtime_reconstruction_passed']);self.assertLess(error.max(),r['agreement_tolerance'])
        self.assertTrue(np.all(f['viscous_dt']>f['convective_dt']))
        for case in r['regions'].values():
            self.assertEqual(case['convective_limited_nodes']+case['viscous_limited_nodes']+case['near_tie_nodes'],case['nodes'])
            self.assertEqual(case['viscous_limited_nodes'],0)
        self.assertGreater(r['regions']['wall_nodes']['viscous_over_convective_dt_quantiles'][0],1.27)
        self.assertGreater(r['regions']['wall_nodes']['acoustic_fraction_quantiles'][0],.9994)
        self.assertFalse(r['aerodynamic_validated']);self.assertFalse(r['actual_design_eligible']);self.assertIsNone(r['qualified_coefficients'])
