import json
import gzip
import hashlib
from pathlib import Path
import tempfile
import unittest
import numpy as np
from aero.e387_boundary_mesh import inspect_mesh, polygon_distance, resample_wall, read_su2
from aero.su2_backend import binary_hash


def ring_text(reverse=False):
    cells = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    if reverse:
        cells[0] = cells[0][::-1]
    lines = ['NDIME= 2', 'NELEM= 4'] + ['9 '+' '.join(map(str, c)) for c in cells]
    lines += ['NPOIN= 8']
    points = [(-2,-2),(2,-2),(2,2),(-2,2),(-1,-1),(1,-1),(1,1),(-1,1)]
    lines += [f'{x} {y} {i}' for i, (x,y) in enumerate(points)]
    lines += ['NMARK= 2']
    for name, ids in [('Airfoil', [4,5,6,7]), ('Farfield', [0,1,2,3])]:
        lines += [f'MARKER_TAG= {name}', 'MARKER_ELEMS= 4']
        lines += [f'3 {a} {b}' for a,b in zip(ids, ids[1:]+ids[:1])]
    return '\n'.join(lines)+'\n'


class BoundaryMeshTests(unittest.TestCase):
    def test_analytic_annulus_and_inversion_rejection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'ring.su2'; path.write_text(ring_text())
            result = inspect_mesh(path)
            self.assertEqual(result['nodes'], 8)
            self.assertEqual(result['quads'], 4)
            self.assertEqual(result['minimum_winding_normalized_cell_area'], 3.)
            np.testing.assert_allclose(result['wall_normal_cell_height_quantiles'], 1.)
            self.assertEqual(result['annulus_euler_characteristic'], 0)
            path.write_text(ring_text(True))
            self.assertEqual(inspect_mesh(path)['raw_clockwise_cells'], 1)
            path.write_text(ring_text().replace('9 0 1 5 4', '9 0 5 1 4'))
            with self.assertRaises(ValueError):
                inspect_mesh(path)
            path.write_text(ring_text().replace('MARKER_TAG= Farfield', 'MARKER_TAG= wrong'))
            with self.assertRaises(ValueError):
                inspect_mesh(path)

    def test_distances_and_reference_resampling(self):
        square = np.array([[0,0],[1,0],[1,1],[0,1]])
        np.testing.assert_allclose(polygon_distance([[.5,0],[.5,.5],[2,.5]], square), [0,.5,1])
        source = np.loadtxt('output/e387_reference_contours/20261115/measured_distance.csv', delimiter=',', skiprows=1)
        coarse, fine = resample_wall(source), resample_wall(source, .5)
        np.testing.assert_array_equal(fine[[0,-1]], source[[0,-2]])
        self.assertTrue(np.any(np.all(fine == [0,0], axis=1)))
        self.assertLess(polygon_distance(source[:-1], fine).max(), 1e-5)
        self.assertLess(polygon_distance(source[:-1], fine).max(), polygon_distance(source[:-1], coarse).max())

    def test_lossless_archive_reader(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'ring.su2'
            Path(str(path)+'.gz').write_bytes(gzip.compress(ring_text().encode(), mtime=0))
            self.assertEqual(inspect_mesh(path)['quads'], 4)

    def test_selected_mesh_and_retained_failures(self):
        root = Path('output/e387_boundary_mesh/20261115')
        selected = root/'pilot16'
        saved = json.loads((selected/'inspection.json').read_text())
        self.assertTrue(saved['development_targets_passed'])
        actual = inspect_mesh(selected/'mesh.su2')
        for key, value in actual.items():
            self.assertEqual(value, saved[key])
        self.assertGreaterEqual(actual['minimum_scaled_corner_jacobian'], .1)
        self.assertEqual(actual['cells_below_corner_quality_0p1'], 0)
        self.assertFalse(actual['cfd_mesh_accepted'])
        self.assertFalse(actual['aerodynamic_validated'])
        for folder in sorted(root.glob('pilot*')):
            if (folder/'archive.json').exists():
                manifest = json.loads((folder/'archive.json').read_text())
                packed = (folder/'mesh.su2.gz').read_bytes()
                self.assertEqual(hashlib.sha256(packed).hexdigest(), manifest['compressed_sha256'])
                self.assertEqual(hashlib.sha256(gzip.decompress(packed)).hexdigest(), manifest['mesh_sha256'])
        failed = json.loads((root/'pilot05/inspection.json').read_text())
        self.assertFalse(failed['geometry_mesh_screen_passed'])
        clockwise = json.loads((root/'pilot11/inspection.json').read_text())
        self.assertTrue(clockwise['geometry_mesh_screen_passed'])
        self.assertGreater(clockwise['raw_clockwise_cells'], 0)
