import hashlib
import json
from pathlib import Path
import unittest
from aero.polars import validate_polar


class PolarDiagnosisTests(unittest.TestCase):
    def test_real_campaign_evidence_and_null_failures(self):
        root = Path('output/aero_polar_diagnosis/20261109')
        documents = list(root.rglob('polar.json'))
        self.assertEqual(len(documents), 10)
        for path in documents:
            data = validate_polar(json.loads(path.read_text()))
            for name, expected in data['artifact_sha256'].items():
                actual = hashlib.sha256((path.parent/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
                self.assertEqual(actual, expected, str(path.parent/name))
            self.assertFalse(data['aerodynamic_validated'])

    def test_controlled_numerical_matrix(self):
        root = Path('output/aero_polar_diagnosis/20261109/numerical_matrix')
        data = [json.loads(p.read_text()) for p in sorted(root.glob('*/polar.json'))]
        self.assertEqual(len(data), 4)
        requests = [{k:v for k,v in d['request'].items() if k!='panels'} for d in data]
        self.assertTrue(all(r==requests[0] for r in requests))
        self.assertEqual({d['request']['panels'] for d in data}, {160,240})
        self.assertEqual(len({d['cache_key'] for d in data}), 4)
        self.assertTrue(all(not d['complete_solver_polar'] for d in data))
