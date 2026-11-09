import unittest
import numpy as np
from helical_smooth_sections import SmoothSections
from helical_design import derived,load_design
from helical_thickness import deform_profiles
from profile_placement import extract_profiles,curve
from tools.check_section_smoothness import mismatch
class SmoothSectionTests(unittest.TestCase):
 def test_reference_shapes_and_intermediate_tangency(self):
  source,_=extract_profiles()
  for path in ['designs/helical_sweep_20261105/doe1105base.json','designs/helical_sweep_20261105/doe1105c03.json']:
   controls=derived(load_design(path));refs=deform_profiles(source,controls['chord_scale'],controls['thickness_ratio_multiplier'],True)
   law=SmoothSections(refs,controls['settings'])
   profiles=law.profiles(129)
   for old,new in zip(law.references,profiles[::64]):
    for a,b in zip(old['segments'],new['segments']):
     np.testing.assert_allclose(curve(a,1001),curve(b,1001),atol=1e-9,rtol=0)
   self.assertLess(max(max(mismatch(p)) for p in profiles),2e-6)
if __name__=='__main__':unittest.main()
