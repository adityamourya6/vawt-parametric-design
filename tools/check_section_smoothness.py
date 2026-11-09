"""Measure circumferential G1 compatibility of the experimental section law."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import BSpline
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from helical_sections import intermediate_profiles

def mismatch(profile):
 tangents=[]
 for segment in profile['segments']:
  cp=np.array(segment['control_points_mm']);w=np.array(segment['weights'])
  b=BSpline(segment['knots'],np.column_stack([cp*w[:,None],w]),segment['degree']);d=b.derivative()
  tangents.append([(d(t)[:2]*b(t)[2]-b(t)[:2]*d(t)[2])/b(t)[2]**2 for t in [0.,1.]])
 angles=[]
 for v,w in [(tangents[0][-1],tangents[2][0]),(tangents[1][-1],tangents[2][-1])]:
  angles.append(float(np.degrees(np.arccos(np.clip(abs(v@w)/(np.linalg.norm(v)*np.linalg.norm(w)),0,1)))))
 return angles

def main():
 study=ROOT/'output/intermediate_section_study/20261109c'
 rows=[]
 for record in json.loads((study/'results.json').read_text()):
  inputs=json.loads((ROOT/'output/native_loft_reconstruction'/record['run']/'inputs.json').read_text())
  refs=[p for p in inputs['profiles'] if p['height_fraction'] in [0.,.5,1.]]
  profiles=intermediate_profiles(refs,129)
  samples=[{'s':p['height_fraction'],'join_angles_deg':mismatch(p)} for p in profiles]
  peak=max(samples,key=lambda row:max(row['join_angles_deg']))
  rows.append({'case':record['case'],'height_planes':129,'max_join_tangent_mismatch_deg':max(peak['join_angles_deg']),'peak_s':peak['s'],'passed_g1_target':max(peak['join_angles_deg'])<=1e-4,'target_deg':1e-4,'samples':samples})
 (study/'analytic_section_smoothness.json').write_text(json.dumps(rows,indent=2))
 print([(r['case'],r['max_join_tangent_mismatch_deg']) for r in rows])

if __name__=='__main__':main()
