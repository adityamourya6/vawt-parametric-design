import json
import unittest
from pathlib import Path

from aero import rvat_validation as rv
from aero.momentum import MODEL
from aero.qblade_reference import QBladePolar

RESULTS = Path('output/rotor_validation/20261120/results.json')


class RvatValidationTests(unittest.TestCase):
    def test_sources_match_manifest(self):
        identity = rv.verify_sources()
        self.assertEqual(len(identity['rvat_commit']), 40)

    def test_curve_loading_and_missing_speed_flag(self):
        curve = rv.load_curve('0.4')
        self.assertEqual(len(curve), 31)
        self.assertEqual([p['tsr'] for p in curve], sorted(p['tsr'] for p in curve))
        flagged = [p for p in curve if p['tow_speed_source'] != 'measured_mean']
        self.assertTrue(flagged)
        self.assertTrue(all(p['tow_speed_m_s'] == .4 for p in flagged))
        self.assertTrue(all(p['tow_speed_source'] == 'measured_mean' for p in rv.load_curve('1.0')))

    def test_experiment_and_dms_use_same_reference_area(self):
        # Upstream Cp uses A = D*H = 1 m^2; the straight DMS uses 2*R*H.
        self.assertAlmostEqual(2*rv.ROTOR.radius_m*rv.ROTOR.height_m, 1.)
        self.assertAlmostEqual(rv.chord_reynolds(1., 2.), 2.8e5)

    def test_archived_summaries_reproduce_from_points(self):
        result = json.loads(RESULTS.read_text())
        for case in result['cases']:
            self.assertEqual(rv.summarize(case['points']), case['summary'])

    def test_archived_peak_point_reproduces(self):
        result = json.loads(RESULTS.read_text())
        case = next(c for c in result['cases']
                    if c['nominal_tow_speed_m_s'] == 1. and c['closure'] == MODEL)
        point = next(p for p in case['points'] if p['dms_cp'] is not None)
        speed = next(p['tow_speed_m_s'] for p in rv.load_curve('1.0') if p['tsr'] == point['tsr'])
        polar = QBladePolar(rv.POLAR, re_interpolation='log')
        self.assertEqual(rv.predict(polar, speed, point['tsr'], MODEL)['cp'], point['dms_cp'])


if __name__ == '__main__':
    unittest.main()
