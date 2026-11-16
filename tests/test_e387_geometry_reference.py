import csv
import json
from pathlib import Path
import unittest
import numpy as np
from aero.su2_backend import binary_hash

ROOT = Path('references/aero/e387_nasa_tm4062')


class GeometryReferenceTests(unittest.TestCase):
    def test_source_identity_and_coordinate_contract(self):
        source = json.loads((ROOT/'geometry_source.json').read_text())
        self.assertEqual(binary_hash(ROOT/source['source_pdf']), source['source_pdf_sha256'])
        self.assertEqual(binary_hash(ROOT/source['csv']), source['csv_sha256'])
        with (ROOT/source['csv']).open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(set(r['surface'] for r in rows), {'upper', 'lower'})
        for side in ['upper', 'lower']:
            subset = [r for r in rows if r['surface'] == side]
            self.assertEqual(len(subset), source[side+'_rows'])
            values = np.array([[float(r[k]) for k in ['x_over_c', 'z_design_over_c', 'z_measured_over_c']]
                               for r in subset])
            self.assertTrue(np.all(np.isfinite(values)))
            self.assertTrue(np.all(np.diff(values[:, 0]) > 0))
            np.testing.assert_array_equal(values[0], [0, 0, 0])
            self.assertEqual(values[-1, 0], 1.)
        upper, lower = rows[29], rows[-1]
        self.assertAlmostEqual(float(upper['z_design_over_c'])-float(lower['z_design_over_c']), .00166)
        self.assertAlmostEqual(float(upper['z_measured_over_c'])-float(lower['z_measured_over_c']), .00245)
        self.assertFalse(source['interpolation_or_registration_applied'])
