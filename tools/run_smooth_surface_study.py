"""Regenerate and verify the same frozen designs through one direct-surface pipeline."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from verify_helical_candidate import artifact_sha256

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--batch',required=True);p.add_argument('--prefix',required=True);p.add_argument('--cases',nargs='+',default=['base','c03']);args=p.parse_args()
 if not args.batch.isalnum() or not args.prefix.isalnum() or not set(args.cases)<=set(['base']+[f'c{i:02}' for i in range(1,11)]):p.error('Use alphanumeric identifiers and frozen case suffixes')
 out=ROOT/'output/direct_surface_studies'/args.batch;out.mkdir(parents=True,exist_ok=False);(out/'logs').mkdir()
 reference=ROOT/'output/verified_assembly/vawt_verified.SLDPRT';before=artifact_sha256(reference)
 runs=[args.prefix+s for s in args.cases]
 commands=[('equation_surface','build_direct_surface_candidates.py',['--prefix',args.prefix,'--cases',*args.cases]),('native_import','import_direct_surface_candidates.py',['--prefix',args.prefix,'--batch',args.batch,'--cases',*args.cases]),('finished_body','evaluate_intermediate_sections.py',['--batch',args.batch]),('native_joins','check_native_smooth_joins.py',['--runs',*runs]),('independent_export','check_direct_surface_export.py',['--runs',*runs])]
 for stage,script,flags in commands:
  with (out/'logs'/(stage+'.log')).open('w',encoding='utf-8') as f:
   result=subprocess.run([sys.executable,str(ROOT/'tools'/script),*flags],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
  log_path=out/'logs'/(stage+'.log')
  log_path.write_text(log_path.read_text(encoding='utf-8').rstrip()+'\n',encoding='utf-8')
  print(stage,result.returncode,flush=True)
  if result.returncode:raise RuntimeError(f'{stage} failed; preserve evidence in {out}')
 rows=[]
 for suffix,run in zip(args.cases,runs):
  folder=ROOT/'output/native_loft_reconstruction'/run
  load=lambda name:json.loads((folder/name).read_text())
  native=load('validation.json');finished=load('finished_body.json');joins=load('native_join_checks_v2.json');independent=load('independent_projection_checks_v2.json');surface=load('surface_definition.json');inputs=load('inputs.json')
  fit=max(r['max_sampled_pole_position_error_mm'] for r in surface['fit_checks'])
  accepted=bool(native['solid']['body_count']==1 and native['solid']['fault_count']==0 and native['solid']['rebuild_result'] and finished['accepted_experimental_blade'] and joins['passed'] and independent['passed'] and fit<=1e-8)
  rows.append({'case':'doe1105'+suffix,'run':run,'source_input_sha256':inputs['source_input_sha256'],'accepted_direct_blade':accepted,'native':native['solid'],'max_surface_fit_error_mm':fit,'finished_body':finished,'native_joins':{k:joins[k] for k in ['tested_smooth_edges','normal_sample_count','max_normal_mismatch_deg','passed']},'independent':{k:independent[k] for k in ['forward_samples','reverse_samples','max_forward_distance_mm','max_reverse_distance_mm','max_reverse_normal_error_deg','passed']},'artifact_sha256':{name:artifact_sha256(folder/name) for name in ['inputs.json','surface_definition.json',run+'.SLDPRT','reconstructed_blade.igs','finished_body.json','native_join_checks_v2.json','independent_projection_checks_v2.json']}})
 after=artifact_sha256(reference)
 report={'construction':'direct_g1_surface_v1','cases':rows,'all_passed':all(r['accepted_direct_blade'] for r in rows),'original_reference_sha256_before':before,'original_reference_sha256_after':after,'original_reference_unchanged':before==after,'scope':'Verified finite single-blade cases under the new tangency-preserving interpolation. External Python parametric regeneration with imported native solids. Not identity with the historical loft baseline, full-domain acceptance, full rotor/support, structural or CFD validation.'}
 (out/'verification.json').write_text(json.dumps(report,indent=2))
 if not report['all_passed'] or before!=after:raise RuntimeError('Joint acceptance failed')
 print('ALL_PASSED',runs,flush=True)
if __name__=='__main__':main()
