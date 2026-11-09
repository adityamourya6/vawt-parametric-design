import json
from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from finished_body_gate import evaluate
from verify_helical_candidate import artifact_sha256

class IntermediateStudyTests(unittest.TestCase):
 def test_dense_refinement_and_analytic_join_rejections_are_retained(self):
  rows=json.loads((ROOT/'output/intermediate_section_study/20261109d/evaluation.json').read_text())
  self.assertEqual(len(rows),1)
  row=rows[0]
  self.assertEqual(row['section_count'],33)
  self.assertTrue(row['native_solid_created'])
  self.assertEqual(row['finished_body']['sample_count'],13772)
  self.assertFalse(row['finished_body']['accepted_experimental_blade'])
  smooth=json.loads((ROOT/'output/intermediate_section_study/20261109c/analytic_section_smoothness.json').read_text())
  self.assertEqual(len(smooth),11)
  self.assertTrue(all(not r['passed_g1_target'] and r['max_join_tangent_mismatch_deg']>7 for r in smooth))

 def test_same_eleven_inputs_native_results_and_finished_gate_replay(self):
  rows=json.loads((ROOT/'output/intermediate_section_study/20261109c/evaluation.json').read_text())
  self.assertEqual(len(rows),11)
  for row in rows:
   self.assertTrue(row['native_solid_created'])
   source=ROOT/'designs/helical_sweep_20261105'/(row['case']+'.json')
   self.assertEqual(artifact_sha256(source),row['input_sha256'])
   out=ROOT/'output/native_loft_reconstruction'/row['run']
   inputs=json.loads((out/'inputs.json').read_text())
   self.assertEqual(inputs['design'],json.loads(source.read_text()))
   native=json.loads((out/'validation.json').read_text())
   self.assertEqual(native['solid']['body_count'],1)
   self.assertEqual(native['solid']['fault_count'],0)
   expected=row['finished_body']
   with np.load(out/'equation_expected.npz') as data:
    actual=evaluate(np.loadtxt(out/'equation_distances.csv',delimiter=','),data['normals'],data['groups'],expected['conservative_radius_upper_mm'],expected['outer_radius_limit_mm'])
   self.assertEqual(actual['failures'],expected['failures'])
   self.assertFalse(actual['accepted_experimental_blade'])
   self.assertIn('skin_fidelity',actual['failures'])
   self.assertEqual(artifact_sha256(out/'reconstructed_blade.SLDPRT'),expected['native_sha256'])
   if row['case']=='doe1105c07':self.assertIn('radial_envelope',actual['failures'])

if __name__=='__main__':unittest.main()
