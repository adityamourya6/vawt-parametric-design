import gzip
import hashlib
import json
from pathlib import Path
import unittest
import numpy as np

from aero.su2_residual_hotspots import quad_quality,read_mesh
from aero.su2_backend import binary_hash
from aero.su2_continuation_report import options

ROOT=Path('output/su2_linear_effort/20261115/residual_hotspots')


class ResidualHotspotTests(unittest.TestCase):
    def test_winding_invariance_and_concave_degenerate_rejection(self):
        points=np.array([[0.,0.],[10.,0.],[10.,1.],[0.,1.]])
        quality,aspect=quad_quality(points,[[0,1,2,3],[3,2,1,0]])
        np.testing.assert_allclose(quality,[1,1])
        np.testing.assert_allclose(aspect,[10,10])
        concave=np.array([[0.,0.],[1.,0.],[.1,.1],[0.,1.]])
        self.assertLess(quad_quality(concave,[[0,1,2,3]])[0][0],0)
        self.assertEqual(quad_quality(points,[[0,0,1,2]])[0][0],0)

    def test_probe_is_output_only_plus_one_update_and_archive_is_lossless(self):
        spec=json.loads((ROOT/'experiment.json').read_text())
        source=Path(spec['source'])
        self.assertEqual(binary_hash(source/'restart_flow.dat'),spec['checkpoint_sha256'])
        a=options(source/'case.cfg');b=options(ROOT/'probe/case.cfg')
        self.assertEqual({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)},
                         {'ITER','OUTPUT_FILES','VOLUME_OUTPUT'})
        manifest=json.loads((ROOT/'export_manifest.json').read_text())
        compressed=ROOT/'probe/flow.vtk.gz'
        self.assertEqual(binary_hash(compressed),manifest['compressed_sha256'])
        self.assertEqual(hashlib.sha256(gzip.decompress(compressed.read_bytes())).hexdigest(),manifest['vtk_sha256'])
        report=json.loads((ROOT/'hotspots.json').read_text())
        points,quads,_=read_mesh(ROOT/'probe/ogrid_e387.su2')
        quality,_=quad_quality(points,quads)
        self.assertEqual(float(quality.min()),report['minimum_scaled_corner_jacobian'])
        self.assertEqual(int(sum(quality<=0)),report['nonpositive_scaled_corner_cells'])
        for field in report['residual_fields'].values():
            self.assertLess(abs(field['export_minus_history_log10_rms']),1e-6)
            for key in ['top_1_percent_squared_residual_share','near_airfoil_box_squared_residual_share',
                        'downstream_x_gt_1p2_squared_residual_share']:
                self.assertGreaterEqual(field[key],0)
                self.assertLessEqual(field[key],1)
        self.assertFalse(report['cfd_mesh_accepted'])
