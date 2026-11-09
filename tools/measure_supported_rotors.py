"""Read back accepted supported rotors and measure full-model dimensions and volume."""
import argparse
import json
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
 p=argparse.ArgumentParser();p.add_argument('--runs',nargs='+',required=True);args=p.parse_args()
 if not all(r.isalnum() for r in args.runs):p.error('Use alphanumeric runs')
 app=win32.Dispatch('SldWorks.Application');prior=bool(app.CommandInProgress)
 e=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0);w=win32.VARIANT(pythoncom.VT_BYREF|pythoncom.VT_I4,0)
 try:
  app.CommandInProgress=True
  for run in args.runs:
   out=ROOT/'output/helical_supports'/run;target=out/'assembly_measurements.json'
   if target.exists():raise FileExistsError(target)
   native=json.loads((out/'validation.json').read_text());coverage=json.loads((out/'coverage.json').read_text())
   if not native['accepted_native_contact_and_nonoverlap'] or not coverage['passed_sampled_interface_coverage']:raise ValueError('Accepted supported model and coverage required')
   for name,digest in native['sha256'].items():
    if artifact_sha256(out/name)!=digest:raise ValueError('Native fingerprint mismatch')
   path=out/('supported_'+run+'.SLDPRT')
   if path.exists():raise FileExistsError(path)
   shutil.copy2(out/'rotor_supported.SLDPRT',path);before=artifact_sha256(path)
   doc=app.OpenDoc6(str(path),1,1,'',e,w)
   if doc is None:raise RuntimeError(f'Reopen failed: {e.value}')
   try:
    bodies=doc.GetBodies2(0,False) or [];faults=[get0(b,'Check3').Count for b in bodies]
    if len(bodies)!=native['body_count'] or any(faults):raise ValueError('Read-back native body mismatch')
    bounds=[]
    for axis in np.eye(3):
     mins=[];maxs=[]
     for body in bodies:
      a=body.GetExtremePoint(*(-axis).tolist(),0.,0.,0.);b=body.GetExtremePoint(*axis.tolist(),0.,0.,0.)
      if not a[0] or not b[0]:raise RuntimeError('Extreme-point query failed')
      mins.append(float(np.array(a[1:])@axis)*1000);maxs.append(float(np.array(b[1:])@axis)*1000)
     bounds.append([min(mins),max(maxs)])
    volume=sum(float(b.GetMassProperties(1.)[3])*1e9 for b in bodies)
    rotor=json.loads((ROOT/'output/helical_rotors'/run/'validation.json').read_text())
    report={'run':run,'native_filename':path.name,'body_count':len(bodies),'fault_counts':faults,'volume_mm3':volume,'axis_bounds_mm':dict(zip(['X','Y','Z'],bounds)),'axis_dimensions_mm':dict(zip(['X','Y','Z'],[b-a for a,b in bounds])),'minimum_blade_spacing_mm':min(r['minimum_distance_mm'] for r in rotor['pairs']),'conservative_radius_upper_mm':native['conservative_radius_upper_mm'],'conservative_radial_clearance_mm':native['conservative_radial_clearance_mm'],'source_validation_sha256':artifact_sha256(out/'validation.json'),'source_coverage_sha256':artifact_sha256(out/'coverage.json'),'sha256':{path.name:before},'scope':'Read-back native extrema and sum of nonoverlapping solid volumes. No density/material mass, structural strength or CFD performance inferred.'}
    target.write_text(json.dumps(report,indent=2));print('MEASURED',run,report['axis_dimensions_mm'],volume,flush=True)
   finally:
    app.CloseDoc(str(path))
    if artifact_sha256(path)!=before:raise RuntimeError('Measurement changed saved part')
 finally:app.CommandInProgress=prior
if __name__=='__main__':main()
