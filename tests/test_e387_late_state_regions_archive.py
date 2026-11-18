import json
from pathlib import Path
import unittest
from aero.su2_backend import binary_hash

ROOT=Path('output/e387_late_state_regions/20261118/final100')


class LateStateArchiveTests(unittest.TestCase):
    def test_all_native_sources_and_comparison_are_preserved(self):
        r=json.loads((ROOT/'analysis.json').read_text());source=Path(r['source_comparison'])
        self.assertEqual(binary_hash(source/'comparison.json'),r['source_comparison_sha256'])
        for label,files in r['source_states_sha256'].items():
            for name,sha in files.items():self.assertEqual(binary_hash(source/label/name),sha)
        self.assertTrue(r['source_preserved'])

    def test_partitions_norm_shares_and_explicit_non_promotion(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        for case in r['cases'].values():
            self.assertEqual(case['branch_update_endpoints'],[201,301])
            self.assertEqual(case['lineage_endpoints'],[1610,1710])
            self.assertEqual(sum(case['region_counts'].values()),175775)
            self.assertAlmostEqual(sum(case['region_area_fractions'].values()),1)
            self.assertLess(case['native_to_mesh_max_distance'],1e-10)
            for field in case['fields'].values():
                shares=[v['share_of_area_weighted_squared_change'] for v in field['regions'].values()]
                self.assertTrue(all(v is not None and 0<=v<=1 for v in shares))
                self.assertAlmostEqual(sum(shares),1)
        self.assertFalse(r['aerodynamic_validated']);self.assertFalse(r['actual_design_eligible'])
        self.assertIsNone(r['qualified_coefficients'])
