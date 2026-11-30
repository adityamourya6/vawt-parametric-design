import math
import tempfile
import unittest
from pathlib import Path

import numpy as np

from aero import profile_polars as pp


class UnwrapTests(unittest.TestCase):
    def test_sections_are_conformally_wrapped(self):
        for s in (0, 8, 16):
            c = pp.conformity(s)
            self.assertLess(c['te_reconstruction_error_m'], 1e-12)
            self.assertGreater(c['camber_line_radius_min_m'], .124)
            self.assertLess(c['camber_line_radius_max_m'], .129)

    def test_unwrapped_foil_is_near_symmetric_and_closed(self):
        for s in (0, 8, 16):
            u = pp.unwrap(s)
            foil = u['foil']
            self.assertTrue(np.allclose(foil[0], foil[-1]))
            self.assertTrue(np.allclose(foil[0], [1., 0.], atol=1e-9))
            d = pp.describe(foil)
            self.assertLess(abs(d['camber']), .02)                 # wrapped sections: ~0.08-0.10
            self.assertLess(abs(u['twist_le_out_deg']), 2.)        # wrapped chord angle: ~12-14 deg
            self.assertGreater(u['chord_m'], u['horizontal_chord_m'])  # arc length exceeds straight chord
            # XFOIL order: the first half (TE -> LE) is the +y (upper, axis-facing) surface.
            le = int(np.argmin(foil[:, 0]))
            self.assertGreater(foil[1:le, 1].mean(), foil[le+1:-1, 1].mean())


class ViternaTests(unittest.TestCase):
    def setUp(self):
        a = np.arange(-15., 15.5, .5)
        self.rows = [{'alpha': x, 'cl': .1*x, 'cd': .01+1e-4*x*x, 'cm': 0.} for x in a]

    def test_continuous_and_complete(self):
        al, cl, cd, cm = pp.viterna_360(self.rows)
        self.assertEqual(al[0], -180.); self.assertEqual(al[-1], 180.)
        i = int(np.argmin(abs(al-15.)))
        self.assertAlmostEqual(cl[i], 1.5, places=6)
        self.assertLess(abs(cl[i+1]-cl[i]), .05)
        self.assertTrue(np.all(cd > 0))
        j = int(np.argmin(abs(al-90.)))
        self.assertAlmostEqual(cd[j], 2.0, delta=.1)
        # Symmetric input -> odd lift, even drag.
        self.assertTrue(np.allclose(cl, -cl[::-1], atol=1e-9))
        self.assertTrue(np.allclose(cd, cd[::-1], atol=1e-9))

    def test_qblade_polar_file_layout(self):
        table = pp.viterna_360(self.rows)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'t.plr'
            pp.write_qblade_polar(path, {2e5: table, 1e5: table}, 'test', 15.)
            lines = path.read_text().splitlines()
        re_line = next(l for l in lines if l.startswith('REYNOLDS'))
        self.assertEqual([float(x) for x in re_line.split()[1:3]], [1e5, 2e5])
        data = lines[next(i for i, l in enumerate(lines) if l.startswith('AOA'))+1:]
        self.assertEqual(len(data), len(table[0]))
        self.assertEqual(len(data[0].split()), 1+3*2)


if __name__ == '__main__':
    unittest.main()
