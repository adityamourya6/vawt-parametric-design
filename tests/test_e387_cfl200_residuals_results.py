import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_cfl200_residuals import SOURCE
from aero.e387_hybrid_residuals import RESIDUALS
from aero.su2_backend import binary_hash,read_history

ROOT=Path('output/e387_cfl200_residuals/20261119/end602')


class EndpointLocalizationArchiveTests(unittest.TestCase):
    def test_exported_norms_and_partitions_independently_reproduce_report(self):
        r=json.loads((ROOT/'analysis.json').read_text());self.assertTrue(r['localization_verified'])
        self.assertTrue(r['all_raw_history_matches']);self.assertEqual(r['points'],175775)
        self.assertEqual(binary_hash(ROOT/'residual_fields.npz'),r['diagnostic_arrays_sha256'])
        row=read_history(ROOT/'probe/history.csv')[0]
        with np.load(ROOT/'residual_fields.npz',allow_pickle=False) as a:
            masks={name:a['mask_'+name] for name in r['region_counts']}
            self.assertTrue(np.all(np.sum(np.stack(list(masks.values())),axis=0)==1))
            self.assertTrue(np.all(a['area']>0));self.assertTrue(np.all(np.isfinite(a['xy'])))
            for field,history in RESIDUALS:
                values=a[field];energy=values**2
                self.assertTrue(np.all(np.isfinite(values)))
                self.assertLess(abs(float(np.log10(np.sqrt(np.mean(energy))))-row[history]),1e-6)
                detail=r['residuals'][field]
                for name,mask in masks.items():
                    self.assertAlmostEqual(float(energy[mask].sum()/energy.sum()),detail['raw']['regions'][name]['squared_residual_share'])
                for norm in detail['alternative_norms'].values():self.assertAlmostEqual(sum(norm['regions'].values()),1)

    def test_isolated_extra_update_preserves_original_and_does_not_qualify_aerodynamics(self):
        r=json.loads((ROOT/'analysis.json').read_text());spec=json.loads((ROOT/'experiment.json').read_text())
        for name,sha in spec['source_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        self.assertEqual(binary_hash(ROOT/'probe/restart_input.dat'),spec['source_sha256']['restart_flow.dat'])
        batch=json.loads((ROOT/'probe/run.json').read_text())
        self.assertEqual(batch['iteration_offset'],602);self.assertEqual(batch['history_rows'],1)
        self.assertEqual(r['source_lineage'],602);self.assertEqual(r['probe_lineage'],603)
        self.assertFalse(any(r['inner_misses'].values()));self.assertTrue(all(r['protected'].values()))
        self.assertIsNone(r['qualified_coefficients']);self.assertFalse(r['aerodynamic_validated'])
        self.assertFalse(r['actual_design_eligible']);self.assertFalse(r['root_cause_established'])
