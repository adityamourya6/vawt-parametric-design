import gzip
import hashlib
import json
from pathlib import Path
import unittest
from aero.e387_thread_repeat import SOURCE, PROTECTED
from aero.su2_backend import binary_hash, read_history
from aero.su2_continuation_report import options

ROOT=Path('output/e387_thread_repeat/20261116/threads4')


class ThreadRepeatTests(unittest.TestCase):
    def test_execution_identity_and_predeclared_release_decision(self):
        spec=json.loads((ROOT/'experiment.json').read_text()); report=json.loads((ROOT/'analysis.json').read_text())
        folder=ROOT/'run'; batch=json.loads((folder/'run.json').read_text())
        self.assertEqual(batch['status'],'batch_completed'); self.assertEqual(batch['threads'],4)
        self.assertEqual(batch['iteration_offset'],702); self.assertEqual(batch['history_rows'],5)
        self.assertEqual(options(folder/'case.cfg'), options(SOURCE/'case.cfg'))
        self.assertEqual(set(spec['source_sha256']),set(PROTECTED))
        for name,sha in spec['source_sha256'].items(): self.assertEqual(binary_hash(SOURCE/name),sha)
        self.assertEqual(binary_hash(folder/'restart_input.dat'),spec['source_sha256']['restart_input.dat'])
        self.assertEqual(binary_hash(folder/'case.cfg'),batch['input_sha256']['case.cfg'])
        self.assertEqual(batch['executable_sha256'],spec['executable_sha256'])
        self.assertEqual(hashlib.sha256(gzip.decompress((folder/'mesh.su2.gz').read_bytes())).hexdigest(),spec['mesh_sha256'])
        rows=read_history(folder/'history.csv'); self.assertEqual(len(rows),5)
        for key,count in report['linear_target_misses'].items(): self.assertEqual(sum(r[key]>-6 for r in rows),count)
        passed=(max(report['state_max_scaled_differences'].values())<=spec['state_max_scaled_tolerance'] and
                max(report['force_max_scaled_differences'].values())<=spec['force_scaled_tolerance'] and
                max(report['residual_max_log_differences'].values())<=spec['residual_log_tolerance'] and
                not any(report['linear_target_misses'].values()))
        self.assertEqual(report['thread_repeat_passed'],passed)
        self.assertEqual(report['selected_threads_for_next_trial'],4 if passed else 1)
        self.assertTrue(all(report['source_preserved'].values()))
        self.assertFalse(report['aerodynamic_validated']); self.assertFalse(report['actual_design_eligible'])
        self.assertIsNone(report['qualified_coefficients'])
