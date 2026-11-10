import copy
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from aero.geometry import export_geometry
from aero.blade_element import relative_velocity, section_load, shaft_torque, rotation
from aero.polars import PolarFamily, PolarUnavailable, PolarCache, validate_polar
from aero.xfoil import parse_polar


ROOT = Path('output/aero_foundation/20261109')


class AeroFoundationTests(unittest.TestCase):
    def test_real_sections_and_native_volume(self):
        source = Path('output/native_loft_reconstruction/g1repeat1109base')
        design = json.loads((source / 'inputs.json').read_text())['design']
        g = export_geometry(design)
        native = json.loads((source / 'validation.json').read_text())['solid']['volume_m3']
        self.assertLess(abs(g['sampled_blade_volume_m3'] / native - 1), .002)
        self.assertAlmostEqual(sum(s['height_integration_weight_m'] for s in g['stations']), .410)
        for s in g['stations']:
            f = s['strip_frame']; basis = np.array([f['chord'], f['normal'], f['span']]).T
            np.testing.assert_allclose(basis.T @ basis, np.eye(3), atol=1e-12)
            self.assertAlmostEqual(np.linalg.det(basis), 1.)
            np.testing.assert_allclose(np.array(s['leading_edge_m']) + s['shape']['chord_m'] * basis[:, 0], s['trailing_edge_m'], atol=1e-12)
        self.assertFalse(g['applicability']['polar_data_ready'])

    def test_rotation_relative_flow_and_torque_sign(self):
        np.testing.assert_allclose(rotation(np.pi/2) @ [1,0,0], [0,0,1], atol=1e-12)
        np.testing.assert_allclose(relative_velocity([1,0,0], 2, [0,0,0]), [0,0,-2])
        self.assertEqual(shaft_torque([0,0,3], [2,0,0]), 6)
        load = section_load([10,0,0], [1,0,0], [0,0,-1], .1, 1.2, 1.8e-5, 1, .1, .2)
        np.testing.assert_allclose(load['force_per_span_N_m'], [.6,0,-6])
        np.testing.assert_allclose(load['pitching_moment_per_span_N'], [0,-.12,0])
        self.assertAlmostEqual(load['reynolds'], 66666.66666666667)
        with self.assertRaises(ValueError):
            section_load([0,0,0], [1,0,0], [0,0,-1], .1, 1.2, 1.8e-5, 1, .1)

    def test_actual_failed_polars_block_interpolation_and_production(self):
        d = json.loads((ROOT / 'low_re_numerical_probe/polar.json').read_text())
        validate_polar(d)
        with self.assertRaises(PolarUnavailable): PolarFamily([d])
        family = PolarFamily([d], diagnostic=True)
        self.assertGreater(family.lookup(4, 100000)['cd'], 0)
        for a in [-4, 0, 2, 20]:
            with self.assertRaises(PolarUnavailable): family.lookup(a, 100000)
        with self.assertRaises(PolarUnavailable): family.lookup(4, 99999)
        bad = copy.deepcopy(d); bad['samples'][1]['cl'] = 1.
        with self.assertRaises(ValueError): validate_polar(bad)
        with tempfile.TemporaryDirectory() as tmp:
            cache = PolarCache(tmp); cache.put(d)
            self.assertEqual(cache.get(d['cache_key']), d)
            bad = copy.deepcopy(d); bad['scope'] = 'different result'
            with self.assertRaises(ValueError): cache.put(bad)

    def test_backend_smoke_polar_parser(self):
        rows = parse_polar((ROOT / 'backend_smoke/polar.txt').read_text())
        self.assertEqual([r['alpha_deg'] for r in rows], [0,2,4])
        self.assertAlmostEqual(rows[1]['cl'], .3084)
        self.assertTrue(all(r['cd'] > 0 for r in rows))
