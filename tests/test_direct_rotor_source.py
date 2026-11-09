import unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from authorize_direct_blade import authorize
class DirectRotorSourceTests(unittest.TestCase):
 def test_all_ten_accepted_blades_can_be_authorized(self):
  runs=['g1repeat1109base','g1repeat1109c03']+[f'g1rest1109c{i:02}' for i in [1,2,4,5,6,8,9,10]]
  for run in runs:
   gate=authorize(ROOT/'output/native_loft_reconstruction'/run,write=False)
   self.assertTrue(gate['accepted_native_blade_and_radius'])
   self.assertIn('finished_body.json',gate['sha256'])
   self.assertIn('native_join_checks_v2.json',gate['sha256'])
   self.assertIn('independent_projection_checks_v2.json',gate['sha256'])
 def test_outside_envelope_c07_cannot_advance(self):
  with self.assertRaisesRegex(ValueError,'radial_envelope'):
   authorize(ROOT/'output/native_loft_reconstruction/g1rest1109c07',write=False)
if __name__=='__main__':unittest.main()
