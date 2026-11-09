import json
from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from verify_helical_candidate import artifact_sha256
from finished_body_gate import evaluate

class RemainingDirectSurfaceTests(unittest.TestCase):
 def test_remaining_nine_and_combined_outcomes(self):
  folder=ROOT/'output/direct_surface_studies/directg1rest1109'
  summary=json.loads((folder/'all_eleven_cases.json').read_text())
  self.assertEqual(summary['new_cases'],9);self.assertEqual(summary['new_accepted'],8)
  self.assertEqual(summary['all_cases'],11);self.assertEqual(summary['all_accepted'],10)
  self.assertTrue(summary['all_native_solids_valid']);self.assertTrue(summary['all_shape_checks_passed'])
  rejected=[r for r in summary['cases'] if not r['accepted']]
  self.assertEqual([r['case'] for r in rejected],['doe1105c07'])
  r=rejected[0];self.assertEqual(r['failures'],['radial_envelope'])
  self.assertGreater(r['radius_lower_mm'],r['outer_radius_limit_mm'])
  self.assertEqual(r['envelope'],'outside')

 def test_new_native_artifacts_inputs_and_recorded_gate_replay(self):
  report=json.loads((ROOT/'output/direct_surface_studies/directg1rest1109/verification.json').read_text())
  self.assertTrue(report['original_reference_unchanged']);self.assertFalse(report['all_passed'])
  expected={'doe1105c01','doe1105c02',*[f'doe1105c{i:02}' for i in range(4,11)]}
  self.assertEqual({r['case'] for r in report['cases']},expected)
  for row in report['cases']:
   out=ROOT/'output/native_loft_reconstruction'/row['run'];source=ROOT/'designs/helical_sweep_20261105'/(row['case']+'.json')
   self.assertEqual(artifact_sha256(source),row['source_input_sha256'])
   self.assertEqual(json.loads((out/'inputs.json').read_text())['design'],json.loads(source.read_text()))
   for name,sha in row['artifact_sha256'].items():self.assertEqual(artifact_sha256(out/name),sha)
   self.assertEqual(row['native']['body_count'],1);self.assertEqual(row['native']['fault_count'],0)
   self.assertTrue(row['native_joins']['passed']);self.assertTrue(row['independent']['passed'])
   with np.load(out/'equation_expected.npz') as data:
    replay=evaluate(np.loadtxt(out/'equation_distances.csv',delimiter=','),data['normals'],data['groups'],row['finished_body']['conservative_radius_upper_mm'],row['finished_body']['outer_radius_limit_mm'])
   self.assertEqual(replay['failures'],row['finished_body']['failures'])
   self.assertEqual(row['accepted_direct_blade'],row['case']!='doe1105c07')

if __name__=='__main__':unittest.main()
