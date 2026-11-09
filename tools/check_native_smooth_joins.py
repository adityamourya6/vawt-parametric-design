"""Read-only native edge-normal checks, excluding caps and intentional sharp guide."""
import json
import argparse
from pathlib import Path
import sys
import numpy as np
import pythoncom
import win32com.client as win32
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_native_loft import get0
from helical_twist import guide_points
from verify_helical_candidate import artifact_sha256

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--runs',nargs='+',default=['directg11109base','directg11109c03']);args=parser.parse_args()
 if not all(run.isalnum() for run in args.runs):parser.error('Use alphanumeric run names')
 app=win32.Dispatch('SldWorks.Application');prior=bool(app.CommandInProgress)
 e=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
 try:
  app.CommandInProgress=True
  for run in args.runs:
   out=ROOT/'output/native_loft_reconstruction'/run
   target=out/'native_join_checks_v2.json'
   if target.exists():raise FileExistsError(target)
   path=out/(run+'.SLDPRT');before=artifact_sha256(path)
   inputs=json.loads((out/'inputs.json').read_text());doc=app.OpenDoc6(str(path),1,1,'',e,w)
   if doc is None:raise RuntimeError(f'Open failed {e.value}')
   try:
    body=doc.GetBodies2(0,False)[0];edges=get0(body,'GetEdges');rows=[];excluded=[]
    for i,edge in enumerate(edges):
     faces=get0(edge,'GetTwoAdjacentFaces2')
     if len(faces)!=2 or any(f is None for f in faces):raise RuntimeError('Open native solid edge')
     surfaces=[get0(f,'GetSurface') for f in faces]
     kinds=[get0(s,'Identity') for s in surfaces]
     if kinds!=[4006,4006]:
      excluded.append({'edge':i,'reason':'planar cap transition','surface_types':kinds});continue
     curve=get0(edge,'GetCurve');parameters=get0(edge,'GetCurveParams2')
     lo=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_R8,0.)
     hi=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_R8,0.)
     closed=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_BOOL,False)
     periodic=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_BOOL,False)
     curve.GetEndParams(lo,hi,closed,periodic)
     endpoints=np.array([curve.Evaluate2(t,0)[:3] for t in [lo.value,hi.value]])
     expected=np.array(parameters[:6]).reshape(2,3)
     endpoint_error=min(np.linalg.norm(endpoints-expected,axis=1).max(),np.linalg.norm(endpoints[::-1]-expected,axis=1).max())*1000
     if endpoint_error>1e-6:raise RuntimeError('Curve domain does not match native edge endpoints')
     samples=[]
     for u in np.linspace(lo.value,hi.value,11)[1:-1]:
      point=np.array(curve.Evaluate2(float(u),0)[:3]);s=float(point[1]*1000/410.)
      if not -1e-8<=s<=1+1e-8:raise RuntimeError('Edge sample outside blade height')
      guide=guide_points([float(np.clip(s,0,1))],inputs['settings'])[0]
      if np.linalg.norm(point*1000-guide)<1e-5:
       samples.append({'intentional_sharp_guide':True});continue
      normals=[np.array(surf.EvaluateAtPoint(*point.tolist())[:3]) for surf in surfaces]
      a,b=normals;angle=float(np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b)),abs(a@b))))
      samples.append({'parameter':float(u),'point_mm':(point*1000).tolist(),'normal_mismatch_deg':angle})
     valid=[r['normal_mismatch_deg'] for r in samples if 'normal_mismatch_deg' in r]
     if valid:rows.append({'edge':i,'sample_count':len(valid),'max_normal_mismatch_deg':max(valid),'samples':samples})
     else:excluded.append({'edge':i,'reason':'intentional sharp guide'})
    maximum=max(r['max_normal_mismatch_deg'] for r in rows)
    report={'edge_count':len(edges),'tested_smooth_edges':len(rows),'normal_sample_count':sum(r['sample_count'] for r in rows),'max_normal_mismatch_deg':maximum,'target_deg':1e-4,'passed':maximum<=1e-4,'edges':rows,'excluded':excluded,'native_sha256':before,'scope':'Sampled native adjacent-face normals across smooth side joins and midheight seams; cap edges and intentional sharp guide excluded. Not a proof of global curvature continuity.'}
    target.write_text(json.dumps(report,indent=2));print('NATIVE_JOINS',run,maximum,report['passed'],flush=True)
   finally:
    app.CloseDoc(str(path))
    if artifact_sha256(path)!=before:raise RuntimeError('Read-only native part changed')
 finally:app.CommandInProgress=prior
if __name__=='__main__':main()
