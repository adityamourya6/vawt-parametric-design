import json
from pathlib import Path
import unittest
from aero.section_qualification import orientation, SOURCE
from aero.polars import validate_polar
from aero.evaluator import _hash

ROOT=Path('output/section_qualification/20261111')


class SectionQualificationTests(unittest.TestCase):
    def test_baseline_motion_follows_geometry_without_approving_operation(self):
        result=orientation(json.loads(SOURCE.read_text()))
        self.assertEqual(len(result['stations']),17)
        for row in result['stations']:
            self.assertGreater(row['chord_dot_positive_motion'],.97)
            self.assertLess(row['positive_rotation_relative_chord_component'],0)
            self.assertGreater(row['opposite_rotation_relative_chord_component'],0)
        self.assertFalse(result['operating_rotation_approved'])

    def test_broad_angle_failure_and_evidence_are_retained(self):
        result=json.loads((ROOT/'summary.json').read_text())
        self.assertEqual(_hash(SOURCE),result['source_geometry_sha256_lf'])
        for panels,count in [(160,2),(240,4)]:
            folder=ROOT/f'midspan_p{panels}'
            polar=validate_polar(json.loads((folder/'polar.json').read_text()))
            self.assertEqual(polar['converged_count'],count)
            for row in polar['samples']:
                if row['alpha_deg']>=20:
                    self.assertNotEqual(row['status'],'converged')
                    self.assertIsNone(row['cl'])
            for name,digest in polar['artifact_sha256'].items():self.assertEqual(_hash(folder/name),digest)
            self.assertFalse(polar['aerodynamic_validated'])
        self.assertFalse(result['actual_design_eligible'])
