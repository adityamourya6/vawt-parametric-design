import json
from pathlib import Path
import tempfile
import unittest
from aero.su2_backend import read_history,binary_hash

ROOT=Path('output/su2_backend/20261111')


class SU2BackendTests(unittest.TestCase):
    def test_archived_batch_runs_export_forces_without_promoting_metrics(self):
        for name,count in [('force_export',54),('custom_smoke_fixed',5)]:
            folder=ROOT/name;report=json.loads((folder/'run.json').read_text())
            self.assertEqual(report['status'],'batch_completed')
            self.assertTrue(report['version_banner_verified'])
            self.assertEqual(report['exit_code'],0)
            history=read_history(folder/'history.csv')
            self.assertEqual(len(history),count)
            self.assertTrue(all(k in history[-1] for k in ['CL','CD','CMz']))
            for file,digest in report['input_sha256'].items():self.assertEqual(binary_hash(folder/file),digest)
            self.assertIsNone(report['metrics'])
            self.assertFalse(report['aerodynamic_validated'])
        failed=json.loads((ROOT/'custom_smoke/run.json').read_text())
        self.assertEqual(failed['status'],'failed');self.assertIsNone(failed['metrics'])

    def test_nonfinite_history_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'history.csv';path.write_text('"CL","CD"\nnan,0.1\n')
            with self.assertRaises(ValueError):read_history(path)
