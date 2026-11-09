"""Import explicit surfaces into native SolidWorks parts without automatic loft fitting."""
import json
import argparse
from pathlib import Path
import shutil
import sys
import numpy as np
import pythoncom
import win32com.client as win32
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_native_loft import get0
from verify_helical_candidate import artifact_sha256

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--prefix',default='directg11109');parser.add_argument('--batch',default='directg11109');parser.add_argument('--cases',nargs='+',default=['base','c03']);args=parser.parse_args()
 if not args.prefix.isalnum() or not args.batch.isalnum() or not set(args.cases)<=set(['base']+[f'c{i:02}' for i in range(1,11)]):parser.error('Use alphanumeric identifiers and frozen case suffixes')
 app=win32.Dispatch('SldWorks.Application');prior=bool(app.CommandInProgress)
 e=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);null=win32.VARIANT(pythoncom.VT_DISPATCH,None)
 study=ROOT/'output/intermediate_section_study'/args.batch;study.mkdir(parents=True,exist_ok=False)
 rows=[]
 try:
  app.CommandInProgress=True
  for suffix in args.cases:
   run=args.prefix+suffix;out=ROOT/'output/native_loft_reconstruction'/run
   inputs=json.loads((out/'inputs.json').read_text())
   step=out/'equation_blade.step'
   doc=app.LoadFile4(str(step),'r',null,e)
   if doc is None:raise RuntimeError(f'STEP import failed {e.value}')
   print('IMPORTED',run,flush=True)
   saved=None
   try:
    bodies=doc.GetBodies2(0,False) or []
    if len(bodies)!=1:raise RuntimeError(f'Expected one solid, got {len(bodies)}')
    body=bodies[0];faults=get0(body,'Check3').Count
    rebuild=bool(doc.ForceRebuild3(False));vol=float(body.GetMassProperties(1.)[3])
    heights=[float(body.GetExtremePoint(0.,sign,0.,0.,0.,0.)[2])*1000 for sign in [-1.,1.]]
    if faults or not rebuild or vol<=0 or not np.allclose(heights,[0,410],atol=1e-5,rtol=0):raise RuntimeError('Native validity or units failed')
    saved=out/(run+'.SLDPRT')
    for target in [saved,out/'reconstructed_blade.igs']:
     if target.exists():raise FileExistsError(target)
     if not doc.Extension.SaveAs(str(target),0,1,null,e,w) or e.value:raise RuntimeError(f'Save failed {e.value}')
    canonical=out/'reconstructed_blade.SLDPRT';shutil.copy2(saved,canonical)
    report={'status':'native_solid_created','construction':'direct_g1_surface_v1','solid':{'body_count':1,'fault_count':faults,'rebuild_result':rebuild,'volume_m3':vol,'height_extremes_mm':heights},'outer_radius_limit_mm':inputs['design']['outer_radius_limit_mm'],'save_errors':0,'native_feature_scope':'Equation-derived STEP imported as a native SolidWorks solid. Python input regeneration, not an editable SolidWorks loft feature tree.','sha256':{name:artifact_sha256(out/name) for name in ['equation_blade.step',saved.name,'reconstructed_blade.SLDPRT','reconstructed_blade.igs']}}
    (out/'validation.json').write_text(json.dumps(report,indent=2))
    rows.append({'case':'doe1105'+suffix,'run':run,'section_count':9,'input_sha256':inputs['source_input_sha256'],'native_solid_created':True})
    (study/'results.json').write_text(json.dumps(rows,indent=2))
    print('NATIVE_VALID',run,vol,heights,flush=True)
   finally:app.CloseDoc(str(saved) if saved else get0(doc,'GetTitle'))
 finally:app.CommandInProgress=prior
if __name__=='__main__':main()
