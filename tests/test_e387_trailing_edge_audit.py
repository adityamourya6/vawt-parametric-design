import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_trailing_edge_audit import alternation,stencil_geometry
from aero.e387_hotspot_transport_audit import edges_from_cells
from aero.su2_backend import binary_hash


class TrailingEdgeAuditTests(unittest.TestCase):
    def test_known_linear_trend_plus_alternation_and_constant(self):
        n=np.arange(20);r=alternation(4+.1*n+.3*(-1.)**n)
        self.assertAlmostEqual(r['signed_alternating_amplitude'],.3)
        self.assertAlmostEqual(r['alternating_share_after_linear_detrend'],1)
        self.assertLess(r['alternating_share_total_variation'],1)
        self.assertIsNone(alternation(np.ones(10))['alternating_share_after_linear_detrend'])

    def test_regular_mesh_stencil_has_uniform_geometry_and_full_directional_coverage(self):
        mesh=np.array([(x,y) for y in [-1,0,1] for x in [-1,0,1]],float)
        cells=[[0,1,4,3],[1,2,5,4],[3,4,7,6],[4,5,8,7]]
        r=stencil_geometry(mesh,cells,edges_from_cells(cells),4)
        self.assertEqual(r['neighbors'],4);self.assertAlmostEqual(r['direction_gram_condition'],1)
        self.assertAlmostEqual(r['minimum_scaled_corner'],1);self.assertAlmostEqual(r['incident_cell_max_to_min_area'],1)

    def test_saved_input_identities_and_scope(self):
        r=json.loads(Path('output/e387_trailing_edge_audit/20261119/end602/analysis.json').read_text())
        for p,sha in r['input_sha256'].items():self.assertEqual(binary_hash(Path(p)),sha)
        self.assertTrue(all(r['input_preserved'].values()))
        self.assertFalse(r['root_cause_established']);self.assertFalse(r['spatial_time_series_available'])
        self.assertFalse(r['physical_frequency_identified']);self.assertIsNone(r['qualified_coefficients'])
