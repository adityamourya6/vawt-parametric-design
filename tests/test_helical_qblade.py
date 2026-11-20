import json
import unittest

from aero import helical_qblade as hq


class HelicalQBladeTests(unittest.TestCase):
    def test_stations_follow_accepted_geometry(self):
        st, rows, r_ref, blades = hq.stations()
        source = json.loads(hq.SOURCE.read_text())
        self.assertEqual(len(st), 17)
        self.assertEqual(blades, 3)
        self.assertAlmostEqual(r_ref, .134, places=9)
        heights = [s[0] for s in st]
        self.assertEqual(heights, sorted(heights))
        self.assertAlmostEqual(heights[-1], .41, places=9)
        # Unwrapped wrap angle agrees with the design total twist within 1 degree.
        self.assertAlmostEqual(st[-1][4], source['design']['parameters']['total_twist_deg'], delta=1.)
        # Chord sits leading-edge-outward by 11-15 degrees at every station.
        self.assertTrue(all(11. < s[3] < 15. for s in st))
        self.assertTrue(all(s[2] <= r_ref for s in st))
        self.assertTrue(all(.13 < r['thickness_to_chord'] < .18 for r in rows))

    def test_flipped_twist_only_changes_twist_sign(self):
        a, _, _, _ = hq.stations(1.)
        b, _, _, _ = hq.stations(-1.)
        for x, y in zip(a, b):
            self.assertEqual(x[:3]+x[4:], y[:3]+y[4:])
            self.assertEqual(x[3], -y[3])

    @unittest.skipUnless((hq.OUTPUT/'results.json').exists(), 'campaign not archived')
    def test_archived_gates_recompute(self):
        archived = json.loads((hq.OUTPUT/'results.json').read_text())
        self.assertEqual(hq.evaluate()['gates'], archived['gates'])


if __name__ == '__main__':
    unittest.main()
