import unittest
import numpy as np
from helical_sections import intermediate_profiles
from profile_placement import extract_profiles, curve
from helical_thickness import deform_profiles

class SectionTests(unittest.TestCase):
 def test_original_planes_are_preserved_and_weights_positive(self):
  source,_=extract_profiles()
  source=deform_profiles(source,1.1,.8,True)
  generated=intermediate_profiles(source,9)
  for a,b in zip(source,generated[::4]):
   for x,y in zip(a['segments'],b['segments']):
    np.testing.assert_allclose(curve(x,1001),curve(y,1001),atol=1e-9,rtol=0)
  for profile in generated:
   for segment in profile['segments']:
    self.assertGreater(min(segment['weights']),0)
  self.assertEqual(len(generated),9)

if __name__=='__main__':unittest.main()
