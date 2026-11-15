import json
from pathlib import Path
import tempfile
import struct
import unittest

from aero.su2_backend import binary_hash
from aero.su2_reproducibility import compare, restart_fields

ROOT = Path('output/su2_reproducibility/20261115/fixed_cfl1')


class ReproducibilityTests(unittest.TestCase):
    def test_recorded_comparisons_replay_and_inputs_match(self):
        report = json.loads((ROOT/'comparison.json').read_text())
        for label, right in [('repeat', 'repeat'), ('split_restart', 'split_second')]:
            actual = compare(ROOT/'continuous', ROOT/right)
            self.assertEqual(actual, report[label])
            self.assertTrue(actual['within_declared_tolerance'])
            self.assertEqual(actual['restart_field_errors']['LM_gamma']['max_abs'], 0)
            self.assertEqual(actual['restart_field_errors']['LM_Re_t']['max_abs'], 0)
        for name in ['continuous', 'repeat', 'split_first', 'split_second']:
            folder = ROOT/name
            run = json.loads((folder/'run.json').read_text())
            for filename, digest in run['input_sha256'].items():
                self.assertEqual(binary_hash(folder/filename), digest)
            self.assertFalse(run['aerodynamic_validated'])

    def test_wrong_binary_precision_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'invalid.dat'
            path.write_bytes(struct.pack('<5i', 535532, 10, 147496, 4, 0))
            with self.assertRaises(ValueError):
                restart_fields(path)
