import json
import tempfile
import unittest
from pathlib import Path

from aero import distributed as ds
from test_optimisation import fake_gate

ENV = {'label': 'test', 'python': '3.14.0', 'packages': {'numpy': '2.3.1'}, 'files': {'qblade_dll': 'a'},
       'git_commit': 'x', 'aero_code_modified': False}


class ManifestTests(unittest.TestCase):
    def test_deterministic_and_partitioned(self):
        a = ds.make_manifest(12, 3, 'standin', seed=1)
        b = ds.make_manifest(12, 3, 'standin', seed=1)
        self.assertEqual(a, b)
        ids = [d['id'] for d in a['designs']]
        self.assertEqual(len(set(ids)), 12)
        self.assertEqual(sorted({d['worker'] for d in a['designs']}), [0, 1, 2])


class RunMergeTests(unittest.TestCase):
    def test_slices_merge_complete_and_rejections(self):
        m = ds.make_manifest(9, 3, 'standin', seed=2)
        with tempfile.TemporaryDirectory() as tmp:
            dirs = []
            for w in range(3):
                d = Path(tmp)/f'w{w}'
                ds.run_slice(m, w, d, {**ENV, 'label': f'w{w}'}, gate=fake_gate)
                dirs.append(d)
            res = ds.merge(m, dirs)
            self.assertTrue(res['complete'])
            self.assertEqual(len(res['rows']), 9)
            # Rerunning a slice is a no-op (results reused when the input hash matches).
            self.assertEqual(ds.run_slice(m, 0, dirs[0], ENV, gate=fake_gate), 0)
            # A tampered input hash is rejected and reported as missing.
            f = next(dirs[1].glob('d*.json'))
            r = json.loads(f.read_text()); r['input_hash'] = 'tampered'; f.write_text(json.dumps(r))
            res = ds.merge(m, dirs)
            self.assertEqual(len(res['rejected']), 1)
            self.assertFalse(res['complete'])

    def test_conflicting_duplicates_flagged(self):
        m = ds.make_manifest(3, 1, 'standin', seed=3)
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp)/'a', Path(tmp)/'b'
            ds.run_slice(m, 0, a, ENV, gate=fake_gate)
            ds.run_slice(m, 0, b, ENV, gate=fake_gate)
            f = next(b.glob('d*.json'))
            r = json.loads(f.read_text())
            if r['objective'] is not None:
                r['objective'] += .5
                f.write_text(json.dumps(r))
                res = ds.merge(m, [a, b])
                self.assertEqual(len(res['conflicts']), 1)
                self.assertFalse(res['complete'])


class EnvironmentTests(unittest.TestCase):
    def test_lock_mismatch_reported(self):
        lock = ds.make_lock(ENV)
        self.assertEqual(ds.check_environment(ENV, lock), [])
        other = {**ENV, 'files': {'qblade_dll': 'b'}, 'packages': {'numpy': '1.26.4'}}
        problems = ds.check_environment(other, lock)
        self.assertTrue(any('qblade_dll' in p for p in problems))
        self.assertTrue(any('numpy' in p for p in problems))

    def test_reference_compare(self):
        ref = [0.1]*144
        self.assertTrue(ds.compare_reference([0.1+5e-5]*144, ref)['pass'])
        self.assertFalse(ds.compare_reference([0.1+5e-3]*144, ref)['pass'])
        self.assertFalse(ds.compare_reference([0.1]*10, ref)['pass'])


if __name__ == '__main__':
    unittest.main()
