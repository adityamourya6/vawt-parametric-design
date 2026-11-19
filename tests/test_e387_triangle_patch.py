import gzip
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from aero.e387_triangle_patch import archive_variant, scaled_corner


class TrianglePatchTests(unittest.TestCase):
    def test_archive_changes_only_selected_point_record(self):
        raw = b"NDIME= 2\r\nNPOIN= 3\r\n0 0 0\r\n1 0 1\r\n0 1 2\r\nNMARK= 0\r\n"
        with TemporaryDirectory() as temp:
            dest = Path(temp) / "mesh.su2.gz"
            identity = archive_variant(raw, dest, {2: [0.25, 1.0]})
            revised = gzip.decompress(dest.read_bytes())
            self.assertEqual(revised, raw.replace(b"0 1 2\r\n", b"0.25 1 2\n"))
            self.assertEqual(identity, hashlib.sha256(revised).hexdigest())

    def test_corner_detects_inversion(self):
        p = np.array([[0., 0.], [1., 0.], [0., 1.]])
        self.assertAlmostEqual(scaled_corner(p), 2 ** -.5)
        self.assertLess(scaled_corner(p[::-1]), 0.)
