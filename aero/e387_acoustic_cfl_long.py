"""Continuous matched CFL2/20 stationarity study with immutable checkpoints."""
import gzip
import json
from pathlib import Path
import re
import shutil
import time
from aero.e387_acoustic_cfl_probe import SOURCE,configuration as pilot_configuration
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_cfl_comparison import diagnostics
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

PILOT=Path('output/e387_acoustic_cfl_probe/20261118/matched10')
CASES={'cfl2':2.0,'cfl20':20.0}
INDICES=[50,100,150,200,250,300]


def configuration(text,cfl):
    text=pilot_configuration(text,cfl)
    for key,value in [('ITER','301'),('OUTPUT_WRT_FREQ','50')]:
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+key)
    return text


def paired_guard(folder):
    folder=Path(folder);reason=history_guard(folder)
    if reason:return reason
    peer='cfl20' if folder.name=='cfl2' else 'cfl2';path=folder.parent/peer/'run.json'
    try:metadata=json.loads(path.read_text())
    except (FileNotFoundError,json.JSONDecodeError):return None
    if metadata.get('status')=='failed':return 'Paired branch ended without completion; registered paired stop'
    return None


def prepare(destination):
    previous=json.loads((PILOT/'analysis.json').read_text());pilot=json.loads((PILOT/'experiment.json').read_text())
    if not all(c['numerically_feasible'] for c in previous['cases'].values()):raise ValueError('Both pilot branches must pass feasibility')
    if any(binary_hash(SOURCE/name)!=sha for name,sha in pilot['source_sha256'].items()):raise ValueError('Protected source changed')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    cfg=options(SOURCE/'case.cfg')
    if cfg.get('WRT_RESTART_OVERWRITE')!='NO' or cfg.get('WRT_SURFACE_OVERWRITE')!='NO':raise ValueError('Numbered outputs required')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False);(root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=pilot['mesh_sha256']:raise ValueError('Mesh changed')
    spec={'source':str(SOURCE),'source_completed_updates':1733,'source_sha256':pilot['source_sha256'],
        'cases':CASES,'updates_each':301,'threads_each':1,'timeout_s_each':5400,'mesh_sha256':pilot['mesh_sha256'],
        'executable_sha256':EXPECTED_BINARY,'pilot_analysis_sha256':binary_hash(PILOT/'analysis.json'),
        'pilot_history_sha256':{label:binary_hash(PILOT/label/'history.csv') for label in CASES},
        'snapshot_indices':INDICES,'snapshot_completed_updates':[v+1 for v in INDICES],
        'primary_window_endpoint_indices':[100,200,300],
        'hypothesis':'Test whether feasible CFL20 approaches stationarity over the declared budget, rather than merely producing larger changes.',
        'acceptance':'Unchanged original three100-window force/density/transition screen; zero inner misses; finite/sign checkpoints; common-start/pilot-prefix identity. Wall norms are observations with no newly fitted threshold. No physical release.',
        'execution_policy':'Two independent one-thread processes may overlap. Concurrent wall times do not establish serial speedup; compare histories and linear effort.',
        'stop_rule':'Existing five-consecutive-inner-target-miss/nonfinite history guard, solver failure,301 updates,5400-second operational bound. A failed peer stops the remaining branch under registered paired-stop policy; distinguish this from its own numerical failure.',
        'decision':'Do not promote lower drag, larger changes or a finite batch as convergence. Preserve failures/partial checkpoints. If no stationarity is demonstrated, no physical/polar or optimization release.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    for label,cfl in CASES.items():(root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),cfl))


def run_branch(destination,label):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    if label not in CASES:raise ValueError('Undeclared case')
    if any(binary_hash(SOURCE/name)!=sha for name,sha in spec['source_sha256'].items()):raise ValueError('Source changed')
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh changed')
    if (root/(label+'_input.cfg')).read_text()!=configuration((SOURCE/'case.cfg').read_text(),CASES[label]):raise ValueError('Prepared settings changed')
    print('Running301 continuous updates from state1733: '+label,flush=True);start=time.perf_counter()
    outcome=run(EXECUTABLE,root/(label+'_input.cfg'),root/'mesh.su2',root/label,iterations=301,threads=1,timeout_s=5400,
        restart_source=SOURCE/'restart_flow.dat',iteration_offset=1733,history_fields=HISTORY,stop_condition=paired_guard)
    (root/label/'timing.json').write_text(json.dumps({'process_wall_seconds_including_import_output':time.perf_counter()-start,'scope':spec['execution_policy']},indent=2)+'\n')
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz')
    print(json.dumps({'case':label,'status':outcome['status'],'stop_reason':outcome.get('stop_reason')},indent=2),flush=True)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());cases={}
    if binary_hash(PILOT/'analysis.json')!=spec['pilot_analysis_sha256']:raise ValueError('Pilot analysis changed')
    for label,cfl in CASES.items():
        folder=root/label;batch=json.loads((folder/'run.json').read_text());parse_error=None
        try:rows=read_history(folder/'history.csv')
        except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc:rows=[];parse_error=str(exc)
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Initial state differs')
        a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg');diff={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
        expected={'ITER','OUTPUT_FILES','OUTPUT_WRT_FREQ'}|({'CFL_NUMBER'} if cfl!=2 else set())
        if diff!=expected:raise ValueError('Unexpected control/physics changes')
        if binary_hash(PILOT/label/'history.csv')!=spec['pilot_history_sha256'][label]:raise ValueError('Pilot history changed')
        prefix=rows[:10]==read_history(PILOT/label/'history.csv');complete=batch['status']=='batch_completed' and len(rows)==301
        indices=sorted(int(p.stem.rsplit('_',1)[1]) for p in folder.glob('restart_flow_*.dat'))
        if complete and indices!=INDICES:raise ValueError('Missing expected checkpoints')
        states=[];errors=[]
        for index in indices:
            try:states.append(snapshot(folder,index,1733))
            except (ValueError,FileNotFoundError) as exc:errors.append({'index':index,'error':str(exc)})
        primary={s['local_inner_iter']:s for s in states if s['local_inner_iter'] in [100,200,300]}
        wall={}
        for left,right in [(100,200),(200,300)]:
            if left in primary and right in primary:wall[f'{left+1}_to_{right+1}']=wall_comparison(folder/primary[left]['wall_file'],folder/primary[right]['wall_file'])
        same=None
        if complete and not errors:
            same={'restart':binary_hash(folder/'restart_flow.dat')==states[-1]['restart']['sha256'],'wall':binary_hash(folder/'surface_flow.vtk')==states[-1]['wall_sha256']}
        misses={key:sum(v[key]>-6 for v in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']};screen=assess(rows)
        checks=complete and prefix and not errors and bool(states) and all(all(s['state_sign_checks'].values()) for s in states) and bool(same) and all(same.values()) and not any(misses.values())
        cases[label]={'batch_status':batch['status'],'stop_reason':batch.get('stop_reason'),'paired_operational_abort':'Paired branch' in (batch.get('stop_reason') or ''),
            'parse_error':parse_error,'full_budget_completed':complete,'completed_updates':len(rows),'pilot10_history_exact':prefix,
            'history_screen':screen,'diagnostics':diagnostics(rows) if len(rows)>=20 else None,'linear_target_misses':misses,
            'flow_linear_iteration_range':[min(v['Linear_Solver_Iterations'] for v in rows),max(v['Linear_Solver_Iterations'] for v in rows)] if rows else None,
            'flow_linear_iterations_total':sum(v['Linear_Solver_Iterations'] for v in rows),
            'fixed_cfl_verified':bool(rows) and all(v['Min CFL']==cfl and v['Max CFL']==cfl for v in rows),
            'snapshots':states,'snapshot_errors':errors,'wall_intervals':wall,'base_equals_final_numbered':same,
            'limited_numerical_checks_passed':bool(checks),'combined_numerical_screen_passed':bool(checks and screen['steady_history_screen_passed']),
            'timing':json.loads((folder/'timing.json').read_text()),'qualified_coefficients':None}
    a,b=options(root/'cfl2/case.cfg'),options(root/'cfl20/case.cfg')
    if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}!={'CFL_NUMBER'}:raise ValueError('Unexpected paired setting changes')
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()):raise ValueError('Protected source changed')
    result={'cases':cases,'source_preserved':preserved,'candidate_promoted':False,'qualified_coefficients':None,
        'aerodynamic_validated':False,'actual_design_eligible':False,
        'limits':'Continuous matched numerical study, not physical time or mesh/domain/experimental validation. Concurrent timing is not a clean serial speedup measurement. Paired aborts must not be relabeled as independent physical failures.'}
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({label:{k:c[k] for k in ['batch_status','completed_updates','pilot10_history_exact','linear_target_misses','combined_numerical_screen_passed']} for label,c in cases.items()},indent=2));return result


if __name__=='__main__':
    import sys
    if sys.argv[1]=='prepare':prepare(sys.argv[2])
    elif sys.argv[1]=='run':run_branch(sys.argv[2],sys.argv[3])
    elif sys.argv[1]=='analyze':analyze(sys.argv[2])
    else:raise ValueError('Expected prepare,run,analyze')
