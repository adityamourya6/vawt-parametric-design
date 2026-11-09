"""Independent off-grid, bidirectional checks on native-exported NURBS patches."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from check_failure_boundary_projections import project
from analyze_iges_baseline import IGES
from compare_native_loft import equations
from compare_twist_identity import Surface
from helical_smooth_sections import SmoothSections
from profile_placement import frame

def check(run):
 out=ROOT/'output/native_loft_reconstruction'/run;target=out/'independent_projection_checks_v2.json'
 if target.exists():raise FileExistsError(target)
 inputs=json.loads((out/'inputs.json').read_text());refs=[p for p in inputs['profiles'] if p['height_fraction'] in (0.,.5,1.)];law=SmoothSections(refs,inputs['settings'])
 rng=np.random.default_rng(20261109);points=[]
 for i in range(24):points.append(law.points(float(rng.uniform(.01,.99)),i%3,float(rng.uniform(.01,.99))))
 for s in (0.,.5,1.):
  for j in range(3):points.append(law.points(s,j,.37))
 forward=project(np.array(points),out/'reconstructed_blade.igs')
 iges=IGES(out/'reconstructed_blade.igs');ids=sorted({int(e['values'][1]) for e in iges.e.values() if e['type']==144});ids=[sid for sid in ids if np.ptp(iges.nurbs_surface(sid,n=3)[0][...,1])>1e-7]
 if len(ids)!=6:raise ValueError('Unexpected side-patch topology')
 specs=equations(iges,ids)['surfaces'];reverse=[]
 for sid,spec in specs.items():
  surface=Surface(spec)
  for uv in rng.uniform(.03,.97,(12,2)):
   point,jac=surface.value_jac(uv);s=float(point[1]/410.)
   if not -1e-8<=s<=1+1e-8:raise ValueError('Native surface outside height range')
   s=float(np.clip(s,0,1));_,er,et=frame(s,law.settings);best=None
   for j in range(3):
    b=law.curve(s,j);d=b.derivative()
    def value(x):
     h=b(float(x[0]));q=h[:2]/h[2];anchor,radial,tangent=frame(s,law.settings)
     return anchor+q[0]*radial+q[1]*tangent-point
    def derivative(x):
     h=b(float(x[0]));dh=d(float(x[0]));q=(dh[:2]*h[2]-h[:2]*dh[2])/h[2]**2
     return (q[0]*er+q[1]*et).reshape(3,1)
    grid=np.linspace(0.,1.,65);seed=grid[np.argmin(np.linalg.norm(law.points(s,j,grid)-point,axis=1))]
    fitted=least_squares(value,[np.clip(seed,1e-12,1-1e-12)],jac=derivative,bounds=([0.],[1.]),ftol=1e-13,xtol=1e-13,gtol=1e-13,max_nfev=100)
    gap=float(np.linalg.norm(fitted.fun))
    if fitted.success and (best is None or gap<best['distance_mm']):
     a=np.cross(jac[:,0],jac[:,1]);a/=np.linalg.norm(a);normal=law.normals(s,j,float(fitted.x[0]));angle=float(np.degrees(np.arctan2(np.linalg.norm(np.cross(a,normal)),abs(a@normal))))
     best={'surface':sid,'native_uv':uv.tolist(),'point_mm':point.tolist(),'height_fraction':s,'segment':j,'section_parameter':float(fitted.x[0]),'distance_mm':gap,'normal_error_deg':angle}
   if best is None:raise ValueError('No converged reverse comparison')
   reverse.append(best)
 max_forward=max(r['distance_mm'] for r in forward);max_reverse=max(r['distance_mm'] for r in reverse);normal=max(r['normal_error_deg'] for r in reverse)
 report={'forward_samples':len(forward),'reverse_samples':len(reverse),'max_forward_distance_mm':max_forward,'max_reverse_distance_mm':max_reverse,'max_reverse_normal_error_deg':normal,'target_mm':1e-6,'normal_target_deg':.001,'passed':max(max_forward,max_reverse)<=1e-6 and normal<=.001,'forward':forward,'reverse':reverse,'scope':'Independent off-grid local projections onto exported NURBS and reverse native samples against intended cross-sections at equal height. Finite bidirectional samples, not a global Hausdorff certificate. Native zero-distance returns are not interpreted as exact equality.'}
 target.write_text(json.dumps(report,indent=2));print('INDEPENDENT',run,max_forward,max_reverse,normal,report['passed'],flush=True)
 return report

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--runs',nargs='+',required=True);args=parser.parse_args()
 if not all(r.isalnum() for r in args.runs):parser.error('Use alphanumeric run names')
 for run in args.runs:check(run)
if __name__=='__main__':main()
