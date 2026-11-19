"""Prospective common-start scalar-limiter test; no coefficient release."""
import gzip
import json
import math
from pathlib import Path
import re
import shutil
from statistics import mean
from aero.e387_cfl200_residuals import SOURCE,protected as protect_export_source
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY

AUDIT=Path('output/e387_hotspot_transport/20261119/end602/analysis.json')
EXPORT=Path('output/e387_cfl200_residuals/20261119/end602')
CASES={'none':'NONE','venkat':'VENKATAKRISHNAN'}


def configuration(text,limiter):
    if limiter not in CASES.values():raise ValueError('Unregistered limiter')
    cfg=options_text(text)
    for key,value in {'CFL_NUMBER':'200.0','LINEAR_SOLVER_ITER':'200','LINEAR_SOLVER_ERROR':'1E-6',
                      'LINEAR_SOLVER_PREC':'LU_SGS','MUSCL_TURB':'YES','SLOPE_LIMITER_TURB':'NONE'}.items():
        if cfg.get(key)!=value:raise ValueError('Source setting differs: '+key)
    for key,value in [('ITER','10'),('OUTPUT_WRT_FREQ','10'),('SLOPE_LIMITER_TURB',limiter)]:
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+key)
    return text


def options_text(text):
    result={}
    for line in text.splitlines():
        line=line.split('%')[0].strip()
        if '=' not in line:continue
        k,v=map(str.strip,line.split('=',1))
        if k in result:raise ValueError('Duplicate option: '+k)
        result[k]=v
    return result


def progress(control,candidate):
    if len(control)!=10 or len(candidate)!=10:raise ValueError('Ten records per branch required')
    delta={key:mean(v[key] for v in candidate[-3:])-mean(v[key] for v in control[-3:])
           for key in ['rms[Rho]','rms[LM_1]','rms[LM_2]']}
    passed=delta['rms[LM_2]']<=-.20 and delta['rms[LM_1]']<=.05 and delta['rms[Rho]']<=.05
    return {'last_three_mean_log10_rms_candidate_minus_control':delta,'prospective_progress_screen_passed':passed}


def prepare(destination):
    audit=json.loads(AUDIT.read_text());prior=json.loads((EXPORT/'analysis.json').read_text())
    if not all(audit['source_preserved'].values()) or not prior['localization_verified']:raise ValueError('Verified audit/export required')
    protect_export_source(EXPORT)
    for name,sha in audit['input_sha256'].items():
        if binary_hash(EXPORT/name)!=sha:raise ValueError('Audited export changed')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False);(root/'.gitignore').write_text('mesh.su2\n')
    names=['case.cfg','history.csv','restart_flow.dat','surface_flow.vtk','run.json','mesh.su2.gz']
    spec={'source':str(SOURCE),'source_lineage':602,'source_sha256':{n:binary_hash(SOURCE/n) for n in names},
        'audit_sha256':binary_hash(AUDIT),'export_analysis_sha256':binary_hash(EXPORT/'analysis.json'),
        'replay_history_sha256':binary_hash(EXPORT/'probe/history.csv'),
        'source_analysis_sha256':binary_hash(SOURCE.parent/'analysis.json'),
        'mesh_sha256':json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2'],
        'executable_sha256':EXPECTED_BINARY,'cases':CASES,'updates_each':10,'threads':1,'timeout_s_each':600,
        'hypothesis':'Unlimited second-order SST/LM scalar reconstruction may contribute to persistent downstream transition residual and coupled transients. Activate scalar slope limiting alone; this affects both SST and LM.',
        'feasibility':'Ten consecutive finite history records, fixed CFL200, zero flow/SST/LM inner-target misses, common exact native input, only declared config differences, finite/sign endpoint at612 and exact base/numbered native/wall identities. First control history record must exactly replay the prior isolated export update.',
        'progress_screen':'Candidate final-three mean log10 RMS Re_theta at least0.20 lower than control; gamma and density final-three mean log10 RMS each no more than0.05 higher. These are prospective engineering triage values, not physical accuracy or original convergence criteria. Feasibility must also pass.',
        'stop_rule':'Five consecutive inner-target misses, any nonfinite/malformed history, solver failure, ten updates or600 seconds per branch. Any single miss rejects feasibility. No automatic extension.',
        'execution':'Serial NONE then VENKATAKRISHNAN. Same native602 and fixed mesh/physics/flow/CFL200/FGMRES/LU_SGS/1e-6/cap200; scalar MUSCL staysYES. This is a changed nonlinear spatial operator, not a matched-accuracy speed comparison.',
        'limits':'No production promotion, physical accuracy, converged coefficients or optimizer labels. Short residual reduction does not qualify eventual convergence. No convection/diffusion/source split or reconstructed-face overshoot is measured.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']:raise ValueError('Mesh differs')
    for label,limiter in CASES.items():(root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),limiter))
    protected(root)


def protected(destination):
    spec=json.loads((Path(destination)/'experiment.json').read_text())
    checks={n:binary_hash(SOURCE/n)==sha for n,sha in spec['source_sha256'].items()}
    for label,path,key in [('audit',AUDIT,'audit_sha256'),('export',EXPORT/'analysis.json','export_analysis_sha256'),
                           ('replay',EXPORT/'probe/history.csv','replay_history_sha256'),('source_analysis',SOURCE.parent/'analysis.json','source_analysis_sha256')]:
        checks[label]=binary_hash(path)==spec[key]
    if not all(checks.values()):raise ValueError('Protected evidence changed')
    return checks


def run_cases(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    for label,limiter in CASES.items():
        protected(root)
        if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh differs')
        cfg=root/(label+'_input.cfg')
        if cfg.read_text()!=configuration((SOURCE/'case.cfg').read_text(),limiter):raise ValueError('Prepared config changed')
        print('Running scalar limiter '+label,flush=True)
        result=run(EXECUTABLE,cfg,root/'mesh.su2',root/label,iterations=10,threads=1,timeout_s=600,
                   restart_source=SOURCE/'restart_flow.dat',iteration_offset=602,history_fields=HISTORY,stop_condition=history_guard)
        shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz')
        print(label+': '+result['status'],flush=True)
        if result['status']!='batch_completed':break


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());cases={};histories={}
    for label,limiter in CASES.items():
        folder=root/label
        if not (folder/'run.json').exists():
            cases[label]={'feasible':False,'status':'not_run'};continue
        batch=json.loads((folder/'run.json').read_text());error=None
        try:rows=read_history(folder/'history.csv')
        except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc:rows=[];error=str(exc)
        histories[label]=rows
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Start differs')
        source,actual=options(SOURCE/'case.cfg'),options(folder/'case.cfg')
        if actual['SLOPE_LIMITER_TURB']!=limiter or actual['ITER']!='10' or actual['OUTPUT_WRT_FREQ']!='10':
            raise ValueError('Declared option values differ')
        changed={k for k in source.keys()|actual.keys() if source.get(k)!=actual.get(k)}
        if changed!={'ITER','OUTPUT_WRT_FREQ'}|({'SLOPE_LIMITER_TURB'} if label=='venkat' else set()):raise ValueError('Unexpected settings')
        complete=batch['status']=='batch_completed' and len(rows)==10
        state=None
        if complete:
            try:state=snapshot(folder,9,602)
            except (ValueError,FileNotFoundError) as exc:error=str(exc)
        same={'restart':binary_hash(folder/'restart_flow.dat')==state['restart']['sha256'],
              'wall':binary_hash(folder/'surface_flow.vtk')==state['wall_sha256']} if state else {}
        misses={key:sum(v[key]>-6 for v in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
        fixed=bool(rows) and all(v['Min CFL']==200 and v['Max CFL']==200 for v in rows)
        finite=bool(rows) and all(all(math.isfinite(v) for v in row.values()) for row in rows)
        feasible=bool(complete and [v['Inner_Iter'] for v in rows]==list(range(10)) and fixed and finite and state and
                      all(state['state_sign_checks'].values()) and all(same.values()) and not any(misses.values()))
        cases[label]={'status':batch['status'],'completed_updates':len(rows),'stop_reason':batch.get('stop_reason'),
            'analysis_error':error,
            'feasible':feasible,'inner_misses':misses,'fixed_cfl_verified':fixed,'finite_history':finite,
            'state':state,'base_equals_numbered':same,'history_screen':assess(rows),
            'flow_linear_range':[min(v['Linear_Solver_Iterations'] for v in rows),max(v['Linear_Solver_Iterations'] for v in rows)] if rows else None}
    replay=bool(histories.get('none')) and histories['none'][0]==read_history(EXPORT/'probe/history.csv')[0]
    screen=progress(histories['none'],histories['venkat']) if all(len(histories.get(k,[]))==10 for k in CASES) else None
    pair_difference=None
    if all(k in histories for k in CASES):
        a,b=options(root/'none/case.cfg'),options(root/'venkat/case.cfg')
        pair_difference=sorted(k for k in a.keys()|b.keys() if a.get(k)!=b.get(k))
        if pair_difference!=['SLOPE_LIMITER_TURB']:raise ValueError('Unexpected paired settings')
    feasible=all(c['feasible'] for c in cases.values()) and replay
    result={'cases':cases,'control_first_record_exact_replay':replay,'paired_config_difference':pair_difference,
        'paired_feasibility_passed':feasible,'progress':screen,
        'candidate_warrants_further_test':bool(feasible and screen and screen['prospective_progress_screen_passed']),
        'protected':protected(root),'candidate_promoted':False,'qualified_coefficients':None,
        'aerodynamic_validated':False,'actual_design_eligible':False,'root_cause_established':False,'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['paired_feasibility_passed','control_first_record_exact_replay','progress','candidate_warrants_further_test']},indent=2))
    return result


if __name__=='__main__':
    import sys
    {'prepare':prepare,'run':run_cases,'analyze':analyze}[sys.argv[1]](sys.argv[2])
