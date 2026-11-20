import json
import math
import unittest

from aero import helical_qblade as hq
from aero import qblade_geometry_probe as gp

RESULTS = hq.OUTPUT/'geometry_check'/'results.json'


def place_qc(station):
    """Pure geometry: put the 0.25c point the way QBlade does (twist about the tangent at the pitch axis)."""
    _, chord, r, twist, circ, paxis = station
    phi = math.radians(circ)
    radial, tangent = (math.sin(phi), math.cos(phi)), (math.cos(phi), -math.sin(phi))
    t = math.radians(twist)
    fwd = (math.cos(t)*tangent[0]+math.sin(t)*radial[0], math.cos(t)*tangent[1]+math.sin(t)*radial[1])
    s = (paxis-.25)*chord  # distance from pitch axis forward to the quarter chord
    x, z = r*radial[0]+s*fwd[0], r*radial[1]+s*fwd[1]
    return math.hypot(x, z), math.degrees(math.atan2(x, z))


class GeometryProbeTests(unittest.TestCase):
    def test_every_anchor_puts_quarter_chord_on_cad(self):
        rows, _ = gp.cad_sections(hq.SOURCE)
        for anchor in ('qc', 'le', 'te'):
            for row, st in zip(rows, gp.qblade_stations(rows, anchor)):
                r, lead = place_qc(st)
                self.assertAlmostEqual(r, row['qc_radius_m'], places=9)
                expected = row['qc_lead_deg']-rows[0][f'{anchor}_lead_deg']
                self.assertAlmostEqual((lead-expected+180) % 360-180, 0., places=7)

    def test_qc_anchor_matches_feasibility_inputs(self):
        rows, _ = gp.cad_sections(hq.SOURCE)
        old, _, _, _ = hq.stations()
        for a, b in zip(gp.qblade_stations(rows, 'qc'), old):
            for x, y in zip(a, b):
                self.assertAlmostEqual(x, y, places=7)

    @unittest.skipUnless(RESULTS.exists(), 'geometry check not archived')
    def test_archived_gates_recompute(self):
        res = json.loads(RESULTS.read_text())
        for anchor, run in res['runs'].items():
            self.assertEqual(run['returncode'], 0)
            self.assertEqual(len(run['panels']), 20)
            r_ok = max(abs(p['radius_error_mm']) for p in run['panels']) <= 1.
            l_ok = max(abs(p['lead_error_deg']) for p in run['panels']) <= .5
            self.assertEqual(res['gates'][f'{anchor}_g1_radius_le_1mm'], r_ok)
            self.assertEqual(res['gates'][f'{anchor}_g2_lead_le_0p5deg'], l_ok)


if __name__ == '__main__':
    unittest.main()
