import json
from pathlib import Path
import sys
import unittest
import numpy as np
from scipy.interpolate import BSpline
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tools'))
from helical_smooth_sections import SmoothSections
from finished_body_gate import evaluate
from verify_helical_candidate import artifact_sha256

class DirectSurfaceTests(unittest.TestCase):
 def test_fresh_pair_passes_unchanged_native_and_shape_gates(self):
  report=json.loads((ROOT/'output/direct_surface_studies/directg1repeat1109/verification.json').read_text())
  self.assertTrue(report['all_passed']);self.assertTrue(report['original_reference_unchanged'])
  self.assertEqual({r['case'] for r in report['cases']},{'doe1105base','doe1105c03'})
  for row in report['cases']:
   self.assertTrue(row['accepted_direct_blade'])
   self.assertTrue(row['native_joins']['passed']);self.assertEqual(row['native_joins']['tested_smooth_edges'],7)
   self.assertTrue(row['independent']['passed']);self.assertEqual(row['independent']['reverse_samples'],72)
   folder=ROOT/'output/native_loft_reconstruction'/row['run']
   source=ROOT/'designs/helical_sweep_20261105'/(row['case']+'.json')
   self.assertEqual(artifact_sha256(source),row['source_input_sha256'])
   self.assertEqual(json.loads((folder/'inputs.json').read_text())['design'],json.loads(source.read_text()))
   for name,sha in row['artifact_sha256'].items():self.assertEqual(artifact_sha256(folder/name),sha)
   with np.load(folder/'equation_expected.npz') as data:
    actual=evaluate(np.loadtxt(folder/'equation_distances.csv',delimiter=','),data['normals'],data['groups'],row['finished_body']['conservative_radius_upper_mm'],row['finished_body']['outer_radius_limit_mm'])
   self.assertTrue(actual['accepted_experimental_blade'])

 def test_surface_coefficients_match_off_grid_equations_and_repeat(self):
  rng=np.random.default_rng(892)
  for suffix in ['base','c03']:
   folder=ROOT/'output/native_loft_reconstruction'/('g1repeat1109'+suffix)
   inputs=json.loads((folder/'inputs.json').read_text());refs=[p for p in inputs['profiles'] if p['height_fraction'] in [0.,.5,1.]];law=SmoothSections(refs,inputs['settings'])
   surface=json.loads((folder/'surface_definition.json').read_text())
   first=ROOT/'output/native_loft_reconstruction'/('directg11109'+suffix)/'surface_definition.json'
   self.assertEqual(surface,json.loads(first.read_text()))
   for index,patch in enumerate(surface['patches']):
    h=np.array(patch['homogeneous_poles_mm']);self.assertGreater(h[...,3].min(),0)
    height=BSpline(patch['height_knots'],h,patch['degree_height']);lo,hi=surface['fit_checks'][index]['height_interval']
    for s,u in rng.uniform(0,1,(25,2)):
     s=lo+(hi-lo)*s
     b=BSpline(patch['profile_knots'],height(s),3);v=b(u)
     np.testing.assert_allclose(v[:3]/v[3],law.points(s,index%3,u),atol=1e-8,rtol=0)

 def test_historical_baseline_still_reproduces_reference(self):
  out=ROOT/'output/native_loft_reconstruction/legacyg11109base'
  report=json.loads((out/'comparison.json').read_text())
  self.assertTrue(report['passed']);self.assertEqual(report['sample_count'],21594)
  self.assertLess(report['max_distance_mm'],1e-6)
  gate=json.loads((out/'candidate_verification.json').read_text());self.assertTrue(gate['accepted_native_blade_and_radius'])

if __name__=='__main__':unittest.main()
