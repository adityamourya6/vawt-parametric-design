import unittest
import numpy as np
from helical_sections import intermediate_profiles, align_profiles, native_sections
from profile_placement import extract_profiles, curve
from helical_thickness import deform_profiles

class SectionTests(unittest.TestCase):
 def test_original_planes_are_preserved_and_weights_positive(self):
  source,_=extract_profiles()
  source=deform_profiles(source,1.1,.8,True)
  generated=intermediate_profiles(source,9)
  for a,b in zip(align_profiles(source),generated[::4]):
   for x,y in zip(a['segments'],b['segments']):
    np.testing.assert_allclose(curve(x,1001),curve(y,1001),atol=1e-9,rtol=0)
  for profile in generated:
   for segment in profile['segments']:
    self.assertGreater(min(segment['weights']),0)
  self.assertEqual(len(generated),9)

 def test_corresponding_endpoints_and_native_approximation(self):
  source,_=extract_profiles()
  source=deform_profiles(source,1.,1.,True)
  sections=intermediate_profiles(source,9)
  native,checks=native_sections(sections,align_profiles(source))
  self.assertEqual(checks,[])
  for section in native:
   a,b,c=[curve(s,2) for s in section['segments']]
   np.testing.assert_allclose(a[0],b[0],atol=1e-7,rtol=0)
   np.testing.assert_allclose(a[-1],c[0],atol=1e-7,rtol=0)
   np.testing.assert_allclose(b[-1],c[-1],atol=1e-7,rtol=0)
  for a,b in zip(sections,native):
   for x,y in zip(a['segments'],b['segments']):
    self.assertLess(np.linalg.norm(curve(x,10001)-curve(y,10001),axis=1).max(),1e-9)

if __name__=='__main__':unittest.main()
