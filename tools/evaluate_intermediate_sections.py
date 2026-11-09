"""Evaluate saved intermediate-section blades against the declared continuous law."""
import argparse
import json
from pathlib import Path
import sys
import shutil
import numpy as np
import pythoncom
import win32com.client as win32
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256
from finished_body_gate import equation_samples,evaluate

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--batch',default='20261109c');args=parser.parse_args()
 study=ROOT/'output/intermediate_section_study'/args.batch
 rows=json.loads((study/'results.json').read_text())
 app=win32.Dispatch('SldWorks.Application');previous=bool(app.CommandInProgress)
 err=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);warn=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
 try:
  app.CommandInProgress=True
  for row in rows:
   if not row['native_solid_created']:continue
   out=ROOT/'output/native_loft_reconstruction'/row['run'];target=out/'finished_body.json'
   if target.exists():continue
   path=out/'reconstructed_blade.SLDPRT';before=artifact_sha256(path)
   inputs=json.loads((out/'inputs.json').read_text());points,normals,groups=equation_samples(inputs)
   np.savetxt(out/'equation_points.csv',np.column_stack([np.arange(len(points)),points]),delimiter=',',fmt='%.15g')
   np.savez_compressed(out/'equation_expected.npz',normals=normals,groups=groups)
   source_path=path
   inspection=out/('inspection_'+row['run']+'.SLDPRT')
   if inspection.exists():raise FileExistsError('Preserve existing inspection copy')
   shutil.copy2(path,inspection)
   path=inspection
   doc=app.OpenDoc6(str(path),1,1,'',err,warn)
   if doc is None:
    inspection.unlink()
    raise RuntimeError(f'Native part unavailable: {err.value}')
   try:
    body=doc.GetBodies2(0,False)[0]
    if get0(body,'Check3').Count:raise RuntimeError('Native body faults')
    supports=[]
    for angle in np.arange(720)*2*np.pi/720:
     d=np.array([np.cos(angle),0.,np.sin(angle)])
     value=body.GetExtremePoint(*d.tolist(),0.,0.,0.)
     if not value[0]:raise RuntimeError('Extreme point query failed')
     supports.append(float(np.array(value[1:])@d)*1000)
    upper=max(supports)/np.cos(np.pi/720)+1e-6
    template=(ROOT/'tools/sample_equation_boundary.swb').read_text()
    for key,value in {'@TARGET@':path,'@INPUT@':out/'equation_points.csv','@OUTPUT@':out/'equation_distances.csv','@ERROR@':out/'equation_error.txt'}.items():
     template=template.replace(key,'"'+str(value).replace('"','""')+'"')
    macro=out/'sample_equation_boundary.swb';macro.write_text(template,encoding='ascii')
    if not app.RunMacro(str(macro),'','main') or (out/'equation_error.txt').exists():raise RuntimeError('Equation boundary macro failed')
    sampled=np.loadtxt(out/'equation_distances.csv',delimiter=',')
    report=evaluate(sampled,normals,groups,upper,inputs['design']['outer_radius_limit_mm'])
    report['native_support_count']=720;report['sampled_radial_lower_mm']=max(supports)
    report['native_sha256']=before;report['case']=row['case'];report['run']=row['run']
    report['sha256']={name:artifact_sha256(out/name) for name in ['inputs.json','validation.json','equation_points.csv','equation_distances.csv','equation_expected.npz','reconstructed_blade.igs']}
    target.write_text(json.dumps(report,indent=2));row['finished_body']=report
    print('GATE',row['case'],report['max_errors_mm'],report['max_normal_error_deg'],report['failures'],flush=True)
   finally:
    app.CloseDoc(str(path))
    if artifact_sha256(source_path)!=before:raise RuntimeError('Native source changed during read-only evaluation')
    inspection.unlink()
   (study/'evaluation.json').write_text(json.dumps(rows,indent=2))
 finally:app.CommandInProgress=previous

if __name__=='__main__':main()
