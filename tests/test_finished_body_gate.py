import json
from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from finished_body_gate import equation_samples,evaluate

class FinishedGateTests(unittest.TestCase):
 def test_rejects_distance_normal_and_envelope_errors(self):
  inputs=json.loads((ROOT/'output/native_loft_reconstruction/sectionsc1109base/inputs.json').read_text())
  points,normals,groups=equation_samples(inputs)
  self.assertTrue(np.all(np.isfinite(points)))
  self.assertEqual(len(points),4268)
  actual=np.column_stack([np.arange(len(points)),np.zeros(len(points)),normals])
  report=evaluate(actual,normals,groups,130.,137.9)
  self.assertTrue(report['accepted_experimental_blade'])
  index=int(np.flatnonzero(np.linalg.norm(normals,axis=1)>.5)[0])
  basis=np.eye(3)[np.argmin(np.abs(normals[index]))]
  perpendicular=np.cross(normals[index],basis)
  actual[index,2:5]=perpendicular/np.linalg.norm(perpendicular)
  self.assertIn('skin_normal_fidelity',evaluate(actual,normals,groups,130.,137.9)['failures'])
  actual[index,2:5]=normals[index]
  actual[groups=='guide',1]=.01
  report=evaluate(actual,normals,groups,140.,137.9)
  self.assertIn('guide_fidelity',report['failures'])
  self.assertIn('radial_envelope',report['failures'])
  with self.assertRaises(ValueError):evaluate(actual[:-1],normals,groups,130.,137.9)

if __name__=='__main__':unittest.main()
