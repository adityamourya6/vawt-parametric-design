import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from build_helical_supports import arm_frame
from profile_placement import BASELINE


class SupportPlacementTests(unittest.TestCase):
    def test_recorded_supported_rotor_retains_all_native_gates(self):
        root = Path(__file__).resolve().parents[1]
        for n, run in [(2, 'supported2native'), (3, 'supported3native'), (4, 'supported4verified')]:
            with self.subTest(blade_count=n):
                report = json.loads((root/f'output/helical_supports/{run}/validation.json').read_text())
                self.assertTrue(report['accepted_native_contact_and_nonoverlap'])
                count = 1+3*n
                self.assertEqual(report['body_count'], count)
                self.assertEqual(report['pair_count'], count*(count-1)//2)
                self.assertEqual(report['positive_intersections'], [])
                self.assertEqual(report['fault_counts'], [0]*count)
                self.assertEqual(len(report['arms']), 2*n)
                self.assertEqual(report['design']['parameters']['blade_count'], n)
                for arm in report['arms']:
                    self.assertLess(arm['blade_gap_mm'], 1e-6)
                    self.assertLess(arm['hub_gap_mm'], 1e-6)
                    self.assertEqual(arm['interface_union_checks'], [{'union_body_count': 1, 'fault_counts': [0]}]*2)
                self.assertGreater(report['conservative_radial_clearance_mm'], 0.)

    def test_recovered_baseline_stations_and_section_frame(self):
        section = json.loads((Path(__file__).resolve().parents[1]/'output/helical_supports/referenceaudit/section.json').read_text())
        for station, heading in [('upper', 70.), ('lower', 160.)]:
            y = section[f'{station}_station_y_mm']
            angle, centre, radial, tangent = arm_frame(y, BASELINE, section, 0.)
            self.assertAlmostEqual(angle, heading, places=10)
            self.assertAlmostEqual(centre[1], y)
            self.assertAlmostEqual(centre@tangent, section['section_tangential_offset_mm'])
            self.assertAlmostEqual(radial@tangent, 0.)
            if station == 'upper':
                np.testing.assert_allclose(centre+63*radial, section['centre_mm'], atol=1e-10)

    def test_nonlinear_stations_are_not_a_fixed_ninety_degree_copy(self):
        section = json.loads((Path(__file__).resolve().parents[1]/'output/helical_supports/referenceaudit/section.json').read_text())
        settings = dict(BASELINE, total_twist_deg=120., twist_distribution=.1)
        upper = arm_frame(section['upper_station_y_mm'], settings, section, 0.)[0]
        lower = arm_frame(section['lower_station_y_mm'], settings, section, 0.)[0]
        self.assertAlmostEqual(lower-upper, 87.59666352116146)
        self.assertGreater(abs(lower-upper-90), 2.)
