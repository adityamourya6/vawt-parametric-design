"""Equation-derived skin samples and experimental finished-body gates."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import BSpline
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from helical_sections import align_profiles,compatible_segments
from helical_twist import guide_points
from profile_placement import frame,twist_rate_deg

LIMITS={'guide_mm':1e-4,'original_profile_mm':1e-7,'skin_mm':1e-3,'normal_deg':1.0}

def equation_samples(inputs):
 if inputs.get('construction') in ('tangent_preserving_sections_v1','direct_g1_surface_v1'):
  return smooth_equation_samples(inputs)
 refs=[p for p in inputs['profiles'] if p['height_fraction'] in (0.,.5,1.)]
 refs=sorted(align_profiles(refs),key=lambda p:p['height_fraction'])
 families=[compatible_segments([p['segments'][j] for p in refs]) for j in range(3)]
 settings=inputs['settings'];rows=[];meta=[];normals=[]
 plane_count=4*(inputs.get('section_count',9)-1)+1
 for s in np.linspace(0.,1.,plane_count):
  i=0 if s<=.5 else 1;t=2*s-i;b=3*t*t-2*t*t*t;db=12*t*(1-t)
  anchor,er,et=frame(float(s),settings);theta=np.radians(twist_rate_deg(s,settings))
  for j,family in enumerate(families):
   h=(1-b)*family[i].c+b*family[i+1].c
   hs=db*(family[i+1].c-family[i].c)
   spline=BSpline(family[i].t,h,3);derivative=spline.derivative();dspline=BSpline(family[i].t,hs,3)
   for u in np.linspace(0.,1.,33):
    v=spline(u);vu=derivative(u);vs=dspline(u);q=v[:2]/v[2]
    qu=(vu[:2]*v[2]-v[:2]*vu[2])/v[2]**2
    qs=(vs[:2]*v[2]-v[:2]*vs[2])/v[2]**2
    p=anchor+q[0]*er+q[1]*et
    du=qu[0]*er+qu[1]*et
    dh=(qs[0]-q[1]*theta)*er+(qs[1]+(settings['guide_radius_mm']+q[0])*theta)*et+np.array([0.,settings['height_mm'],0.])
    n=np.cross(du,dh);n=n/np.linalg.norm(n) if 0<u<1 else np.zeros(3)
    rows.append(p);normals.append(n);meta.append('original_profile' if s in (0.,.5,1.) else 'skin')
 for p in guide_points(np.linspace(0.,1.,1001),settings):
  rows.append(p);normals.append(np.zeros(3));meta.append('guide')
 return np.array(rows),np.array(normals),np.array(meta)

def smooth_equation_samples(inputs):
 from helical_smooth_sections import SmoothSections
 refs=[p for p in inputs['profiles'] if p['height_fraction'] in (0.,.5,1.)]
 law=SmoothSections(refs,inputs['settings'])
 rows=[];normals=[];groups=[]
 u=np.linspace(0.,1.,33)
 for s in np.linspace(0.,1.,4*(inputs.get('section_count',9)-1)+1):
  for j in range(3):
   points=law.points(float(s),j,u);normal=law.normals(float(s),j,u)
   normal[[0,-1]]=0
   rows.extend(points);normals.extend(normal)
   groups.extend(['original_profile' if s in (0.,.5,1.) else 'skin']*len(u))
 for point in guide_points(np.linspace(0.,1.,1001),inputs['settings']):
  rows.append(point);normals.append(np.zeros(3));groups.append('guide')
 return np.array(rows),np.array(normals),np.array(groups)

def evaluate(samples,expected_normals,groups,radius_upper,limit):
 if samples.shape!=(len(groups),5) or not np.all(np.isfinite(samples)) or not np.array_equal(samples[:,0],np.arange(len(groups))):
  raise ValueError('Missing/nonfinite/misordered native finished-body samples')
 report={'tolerances':LIMITS,'sample_count':len(groups),'max_errors_mm':{},'failures':[]}
 for group in ('guide','original_profile','skin'):
  mask=groups==group
  error=float(samples[mask,1].max())
  report['max_errors_mm'][group]=error
  if error>LIMITS[group+'_mm']:report['failures'].append(group+'_fidelity')
 mask=np.linalg.norm(expected_normals,axis=1)>.5
 actual=samples[mask,2:5];den=np.linalg.norm(actual,axis=1)
 if np.any(den<.5):raise ValueError('Missing native normals')
 dots=np.abs(np.sum(actual*expected_normals[mask],axis=1)/den)
 angles=np.degrees(np.arccos(np.clip(dots,0,1)))
 report['normal_sample_count']=len(angles);report['max_normal_error_deg']=float(angles.max())
 if angles.max()>LIMITS['normal_deg']:report['failures'].append('skin_normal_fidelity')
 report['conservative_radius_upper_mm']=radius_upper;report['outer_radius_limit_mm']=limit
 if radius_upper>limit:report['failures'].append('radial_envelope')
 report['accepted_experimental_blade']=not report['failures']
 report['scope']='Finite forward equation-to-native-face distances and unoriented normal comparisons, plus native support-function radial bound. Not a global bidirectional Hausdorff certificate, structural/CFD validation or full rotor acceptance. Normal checks compare intended tangency within smooth sides; the sharp guide corner is excluded.'
 return report
