import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from aero import su2_rotor2d as s2
from aero import su2_rotor_campaign as camp


class DecisionTests(unittest.TestCase):
    def test_failed_numerics_never_pass(self):
        self.assertEqual(camp.decide(False, True, True), 'inconclusive_numerics')
        self.assertEqual(camp.decide(False, False, False), 'inconclusive_numerics')

    def test_agreement_logic(self):
        self.assertEqual(camp.decide(True, True, True), 'qblade_usable_at_cR0p8')
        self.assertEqual(camp.decide(True, True, False), 'qblade_not_usable_at_cR0p8')
        self.assertEqual(camp.decide(True, False, True), 'qblade_not_usable_at_cR0p8')


class CompletionTests(unittest.TestCase):
    def _case(self, root, rows, returncode=0, done=True, steps=4):
        folder = root/'cases'/'x'
        folder.mkdir(parents=True)
        (folder/'case.json').write_text(json.dumps({'steps': steps, 'steps_per_rev': 2, 'omega': 1., 'U': 1., 'radius': 1.}))
        head = '"Time_Iter","Inner_Iter","CMz"\n'
        (folder/'history.csv').write_text(head+''.join(f'{i},19,0.1\n' for i in rows))
        if done:
            (folder/'done.json').write_text(json.dumps({'returncode': returncode}))
        return folder

    def test_complete_requires_success_and_all_steps(self):
        for rows, rc, done, expected in (([0, 1, 2, 3], 0, True, True), ([0, 1, 2], 0, True, False),
                                         ([0, 1, 2, 3], 1, True, False), ([0, 1, 2, 3], 0, False, False),
                                         ([0, 2, 3, 4], 0, True, False)):
            with tempfile.TemporaryDirectory() as tmp, mock.patch.object(camp, 'OUTPUT', Path(tmp)):
                self._case(Path(tmp), rows, rc, done)
                self.assertEqual(camp.cfd_cp('x')['complete'], expected, (rows, rc, done))


class GeometryTests(unittest.TestCase):
    def test_naca_blade_placement(self):
        pts = s2.blade_points(1.25, 0., 12.8)
        te = pts[0]
        le = pts[np.argmax(np.linalg.norm(pts-te, axis=1))]
        self.assertAlmostEqual(np.linalg.norm(le-te), 1., places=3)
        qc = le+.25*(te-le)
        self.assertAlmostEqual(np.linalg.norm(qc), 1.25, places=3)
        self.assertGreater(math.atan2(le[1], le[0]), math.atan2(te[1], te[0]))   # LE leads CCW
        self.assertGreater(np.linalg.norm(le), np.linalg.norm(te))                 # LE outward

    def test_cad_section_placement(self):
        fn, r, info = s2.cad_section_shapes(camp.SECTION_SOURCE, 8)
        p = fn(0)
        te = p[0]
        le = p[np.argmax(np.linalg.norm(p-te, axis=1))]
        self.assertAlmostEqual(np.linalg.norm(le-te), 1., places=6)
        self.assertAlmostEqual(r*info['chord_m'], info['qc_radius_m'], places=12)
        self.assertGreater(math.atan2(le[1], le[0]), math.atan2(te[1], te[0]))
        rot = fn(1)
        self.assertTrue(np.allclose(np.linalg.norm(rot, axis=1), np.linalg.norm(p, axis=1)))


if __name__ == '__main__':
    unittest.main()
