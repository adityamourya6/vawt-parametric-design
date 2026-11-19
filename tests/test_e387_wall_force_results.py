import json
from pathlib import Path
import unittest
import numpy as np
from aero.su2_backend import binary_hash,read_history
from aero.e387_wall_force_replay import SOURCE

ROOT=Path('output/e387_wall_force_replay/20261119/replay5')


class WallForceArchiveTests(unittest.TestCase):
    def test_original_failure_is_preserved_and_four_state_recovery_replays(self):
        original=json.loads(Path('output/e387_wall_force_replay/20261119/replay4/analysis.json').read_text())
        self.assertFalse(original['registered_snapshot_coverage_passed'])
        r=json.loads((ROOT/'analysis.json').read_text());spec=json.loads((ROOT/'experiment.json').read_text())
        self.assertTrue(r['registered_snapshot_coverage_passed']);self.assertEqual(r['snapshot_indices'],[1,2,3,4])
        self.assertTrue(r['numerical_integrity_passed']);self.assertTrue(r['force_reconciliation_passed'])
        self.assertTrue(all(r['shared_original_snapshots_identical'].values()))
        self.assertEqual(read_history(ROOT/'run/history.csv'),read_history(SOURCE/'history.csv')[:5])
        for name,sha in spec['prior_replay_sha256'].items():self.assertEqual(binary_hash(Path(spec['prior_replay'])/name),sha)

    def test_nodal_force_sums_and_localization_conserve_recorded_changes(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        self.assertEqual(binary_hash(ROOT/'wall_drag_contributions.npz'),r['arrays_sha256'])
        with np.load(ROOT/'wall_drag_contributions.npz',allow_pickle=False) as a:
            for index,record in zip(r['snapshot_indices'],r['records']):
                for field,label in [('pressure_drag_','pressure'),('tangential_drag_','tangential_cf')]:
                    self.assertAlmostEqual(float(a[field+str(index)].sum()),record[label]['CD'])
        for delta,local in zip(r['drag_increment_decomposition'],r['exploratory_pressure_localization']):
            self.assertAlmostEqual(delta['history_total'],sum(delta[k] for k in ['pressure','tangential_cf','remainder']))
            self.assertAlmostEqual(delta['pressure'],sum(v['signed_drag_change'] for v in local['regions'].values()))
            self.assertAlmostEqual(1,sum(v['absolute_nodal_change_share'] for v in local['regions'].values()))
        self.assertFalse(r['root_cause_established']);self.assertFalse(r['physical_frequency_identified'])
        self.assertIsNone(r['qualified_coefficients'])
