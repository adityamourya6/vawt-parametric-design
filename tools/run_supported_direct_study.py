"""Serial rotor, support and contact-coverage evaluation of accepted direct-G1 blades."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import win32com.client as win32
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_helical_sweep import documents,cleanup,save_failed_downstream
from verify_helical_candidate import artifact_sha256

def main():
 p=argparse.ArgumentParser();p.add_argument('--batch',required=True);p.add_argument('--cases',nargs='+',required=True);args=p.parse_args()
 if not args.batch.isalnum():p.error('Use a fresh alphanumeric batch')
 summary=json.loads((ROOT/'output/direct_surface_studies/directg1rest1109/all_eleven_cases.json').read_text())
 lookup={r['case'].replace('doe1105',''):r for r in summary['cases']}
 if not set(args.cases)<=set(lookup):p.error('Unknown frozen cases')
 if any(not lookup[c]['accepted'] for c in args.cases):p.error('Only accepted source blades may advance')
 out=ROOT/'output/supported_direct_study'/args.batch;out.mkdir(parents=True,exist_ok=False)
 app=win32.Dispatch('SldWorks.Application');prior=bool(app.CommandInProgress);rows=[]
 references=[ROOT/'output/verified_assembly/vawt_verified.SLDPRT',ROOT/'output/helical_supports/referenceaudit/reference_inspection.SLDPRT']
 before_hashes={str(path.relative_to(ROOT)):artifact_sha256(path) for path in references}
 try:
  app.CommandInProgress=True
  for case in args.cases:
   source=lookup[case];run=source['run'];folder=out/run;folder.mkdir();result={'case':source['case'],'run':run,'blade_count':json.loads((ROOT/'output/native_loft_reconstruction'/run/'inputs.json').read_text())['design']['parameters']['blade_count'],'stages':[],'status':'in_progress'};rows.append(result)
   for stage,script,arguments in [('rotor','build_helical_rotor.py',[run,run]),('supports','build_helical_supports.py',[run,run]),('coverage','check_support_coverage.py',[run])]:
    before=documents(app)
    try:
     log=folder/(stage+'.log')
     with log.open('w',encoding='utf-8') as stream:
      done=subprocess.run([sys.executable,str(ROOT/'tools'/script),*arguments],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT)
     log.write_text(log.read_text(encoding='utf-8').rstrip()+'\n',encoding='utf-8')
     result['stages'].append({'stage':stage,'exit_code':done.returncode,'log':str(log.relative_to(ROOT))})
     print(case,stage,done.returncode,flush=True)
     if done.returncode:
      save_failed_downstream(app,before,folder,stage);result['status']=stage+'_rejected';break
    finally:
     cleanup(app,before,run,folder,stage)
     (out/'results.json').write_text(json.dumps(rows,indent=2))
   else:result['status']='all_recorded_geometric_gates_passed'
   (out/'results.json').write_text(json.dumps(rows,indent=2))
 finally:
  app.CommandInProgress=prior
  after_hashes={str(path.relative_to(ROOT)):artifact_sha256(path) for path in references}
  (out/'reference_preservation.json').write_text(json.dumps({'before':before_hashes,'after':after_hashes,'unchanged':before_hashes==after_hashes,'cad_automation_restored':bool(app.CommandInProgress)==prior},indent=2))
 if before_hashes!=after_hashes:raise RuntimeError('Native reference changed')
 print('COMPLETE',[(r['case'],r['status']) for r in rows],flush=True)
if __name__=='__main__':main()
