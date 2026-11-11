import json
import hashlib
from pathlib import Path
import tempfile
import unittest
import numpy as np
from aero.qblade_reference import QBladePolar,read_graph
from aero.polars import PolarUnavailable


ROOT=Path('output/qblade_reference/20261111')


class QBladeReferenceTests(unittest.TestCase):
    def test_exported_polar_node_recovery_and_bounds(self):
        p=QBladePolar(ROOT/'vendor_export/Polars/NACA_0021_MultiRePolar.plr')
        self.assertEqual(p.table.shape,(117,67))
        for row in p.table[::11]:
            for j,re in enumerate(p.reynolds):
                result=p.lookup(row[0],re)
                np.testing.assert_allclose([result[k] for k in ['cl','cd','cm']],row[1+j*6:4+j*6],atol=1e-12)
        for a,re in [(181,100000),(-181,100000),(0,9999),(0,1e8)]:
            with self.assertRaises(PolarUnavailable):p.lookup(a,re)

    def test_native_graph_short_curves_and_iteration_evidence(self):
        cp=read_graph(ROOT/'cp_curve.txt')['curves']
        self.assertEqual([len(c) for c in cp],[3,1])
        np.testing.assert_allclose(cp[0][:,0],[2,2.5,3])
        iterations=read_graph(ROOT/'iterations.txt')['curves']
        self.assertEqual([int(np.count_nonzero(c[:,1]>=500)) for c in iterations],[0,6,6])
        self.assertTrue(all(len(c)==72 for c in iterations))

    def test_bad_graph_and_re_policy_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'bad.txt';path.write_text('#test\ncurve\nx\ty\nEND\tEND\n1\t2\n')
            with self.assertRaises(ValueError):read_graph(path)
        with self.assertRaises(ValueError):QBladePolar(ROOT/'vendor_export/Polars/NACA_0021_MultiRePolar.plr','guess')

    def test_comparison_keeps_validation_gate_closed(self):
        data=json.loads((ROOT/'comparison.json').read_text())
        self.assertFalse(data['benchmark_validation_passed'])
        self.assertEqual(len(data['python_replay']),12)
        for row in data['python_replay']:
            if row['status']=='incomplete':self.assertIsNone(row['cp'])
            else:self.assertTrue(np.isfinite(row['cp']))
            self.assertFalse(row['actual_design_eligible'])
        for q in data['qblade_curve_quality']:
            self.assertLess(q['max_global_induction_identity_error'],1e-7)
            self.assertFalse(q['convergence_gate_passed'])

    def test_reference_export_fingerprints(self):
        manifest=json.loads((ROOT/'manifest.json').read_text())
        for name,expected in manifest['export_text_sha256_lf'].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),expected)
        self.assertEqual(hashlib.sha256((ROOT/'matched_reference.qpr').read_bytes()).hexdigest(),manifest['native_project_sha256'])
