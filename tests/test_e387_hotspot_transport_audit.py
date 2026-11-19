import json
from pathlib import Path
import unittest
import numpy as np
from aero.e387_hotspot_transport_audit import SOURCE,edges_from_cells,edge_jump
from aero.e387_state_evolution import load_state
from aero.su2_backend import binary_hash
from aero.su2_wall_probe import read_surface

ROOT=Path('output/e387_hotspot_transport/20261119/end602')


class TransportAuditTests(unittest.TestCase):
    def test_mesh_adjacency_has_no_quad_diagonals_and_contrast_is_scaled(self):
        edges=edges_from_cells([[0,1,2,3],[2,1,4]])
        self.assertEqual(set(map(tuple,edges)),{(0,1),(1,2),(2,3),(0,3),(1,4),(2,4)})
        np.testing.assert_allclose(edge_jump(np.array([1.,2.,-2.]),np.array([[0,1],[1,2]])),[.5,2.])

    def test_recorded_input_and_changes_are_reproducible(self):
        r=json.loads((ROOT/'analysis.json').read_text())
        for name,sha in r['input_sha256'].items():self.assertEqual(binary_hash(SOURCE/name),sha)
        mesh,native,_=load_state(SOURCE/'probe/restart_input.dat',175775)
        points,f=read_surface(SOURCE/'probe/flow.vtk')
        # Export order in this particular archive is the original mesh order.
        self.assertLess(float(np.max(abs(points[:,:2]-mesh))),1e-5)
        for name,v in r['one_extra_update_changes'].items():
            self.assertAlmostEqual(float(np.max(abs(f[name]-native[name]))),v['maximum_absolute_change'])
        self.assertEqual(int(np.sum(f['LM_gamma']>1)),r['implementation_bounds']['gamma_above_one_nodes'])
        self.assertTrue(all(r['source_preserved'].values()));self.assertTrue(all(r['original_protected'].values()))
        self.assertFalse(r['root_cause_established']);self.assertFalse(r['residual_terms_separated'])
        self.assertFalse(r['aerodynamic_validated']);self.assertIsNone(r['qualified_coefficients'])
