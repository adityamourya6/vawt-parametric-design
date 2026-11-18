"""Bounded matched shared SST/LM relaxation probe; no physical release."""
import gzip
import json
from pathlib import Path
import re
import shutil
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_cfl_comparison import diagnostics
from aero.e387_preconditioned_long import history_guard
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

SOURCE=Path('output/e387_warm_cfl_long/20261118/recovered301/cfl2')
AUDIT=Path('output/e387_endpoint_residuals/20261118/end1710')
CASES={'r1':1.0,'r4':4.0}


def configuration(text,factor):
    if factor not in CASES.values():raise ValueError('Undeclared scalar factor')
    text,n=re.subn(r'^CFL_REDUCTION_TURB\s*=.*$',f'CFL_REDUCTION_TURB= {factor}',text,flags=re.M)
    if n!=1:raise ValueError('Missing/duplicate scalar factor')
    text,n=re.subn(r'^ITER\s*=.*$','ITER= 20',text,flags=re.M)
    if n!=1:raise ValueError('Missing/duplicate iteration budget')
    return text


def prepare(destination):
    audit=json.loads((AUDIT/'analysis.json').read_text());previous=json.loads((SOURCE.parent/'comparison.json').read_text())
    if not audit['all_raw_history_matches'] or not previous['cases']['cfl2']['full_budget_completed']:raise ValueError('Verified source/audit required')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    cfg=options(SOURCE/'case.cfg')
    if any(cfg.get(k)!=v for k,v in {'CFL_NUMBER':'2.0','CFL_REDUCTION_TURB':'1.0','CFL_ADAPT':'NO','LINEAR_SOLVER_ITER':'80','LINEAR_SOLVER_ERROR':'1E-6'}.items()):raise ValueError('Source settings differ')
    protected={name:binary_hash(SOURCE/name) for name in ['case.cfg','history.csv','restart_flow.dat','surface_flow.vtk','run.json','mesh.su2.gz']}
    if protected['restart_flow.dat']!=previous['cases']['cfl2']['snapshots'][-1]['restart']['sha256']:raise ValueError('Endpoint changed')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    expected=json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2']
    if binary_hash(mesh)!=expected:raise ValueError('Mesh differs')
    spec={'source':str(SOURCE),'source_sha256':protected,'source_completed_updates':1710,'cases':CASES,
        'updates_each':20,'threads':1,'timeout_s_each':1200,'mesh_sha256':expected,'executable_sha256':EXPECTED_BINARY,
        'audit_sha256':binary_hash(AUDIT/'analysis.json'),'control_one_update_history_sha256':binary_hash(AUDIT/'cfl2/history.csv'),
        'hypothesis':'Larger shared scalar pseudo-step may reduce monitored transition residual per update while flow CFL stays2; previous1/2 evidence and downstream raw localization motivate a bounded1/4 test.',
        'acceptance':'Zero inner misses and finite/sign endpoints, exact control probe prefix, same initial state, only scalar factor differs. Compare residuals and wall/force evolution; no short-run setting/physical promotion.',
        'stop_rule':'Existing five-consecutive-inner-target-miss/nonfinite history guard, solver failure,20 updates or1200-second operational bound.',
        'limits':'Both SST and LM scalar stepping changes; not LM-only. Fixed flow CFL does not freeze evolving local dt. Twenty updates cannot qualify the original three-window screen.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    for label,factor in CASES.items():(root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),factor))


def campaign(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh changed')
    for label,factor in CASES.items():
        if any(binary_hash(SOURCE/name)!=sha for name,sha in spec['source_sha256'].items()):raise ValueError('Source changed')
        if (root/(label+'_input.cfg')).read_text()!=configuration((SOURCE/'case.cfg').read_text(),factor):raise ValueError('Prepared settings changed')
        print('Running20 matched updates: '+label,flush=True)
        result=run(EXECUTABLE,root/(label+'_input.cfg'),root/'mesh.su2',root/label,iterations=20,threads=1,
            timeout_s=1200,restart_source=SOURCE/'restart_flow.dat',iteration_offset=1710,history_fields=HISTORY,stop_condition=history_guard)
        shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz');print(label+': '+result['status'],flush=True)
    return analyze(root)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());cases={};histories={}
    for label,factor in CASES.items():
        folder=root/label;batch=json.loads((folder/'run.json').read_text());case={'status':batch['status'],'stop_reason':batch.get('stop_reason'),'qualified_coefficients':None}
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Initial state differs')
        a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg');changes={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
        if changes!=({'ITER'} if factor==1 else {'ITER','CFL_REDUCTION_TURB'}):raise ValueError('Unexpected option changes')
        if batch['status']=='batch_completed':
            rows=read_history(folder/'history.csv');histories[label]=rows
            if len(rows)!=20 or not all(r['Min CFL']==2 and r['Max CFL']==2 for r in rows):raise ValueError('Wrong count/flow CFL')
            case.update({'diagnostics':diagnostics(rows),'history_screen':assess(rows),
                'linear_target_misses':{key:sum(r[key]>-6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
                'endpoint':snapshot(folder,19,1710),'wall_changes_from_source':wall_comparison(SOURCE/'surface_flow.vtk',folder/'surface_flow.vtk')})
            case['base_equals_numbered']={'restart':binary_hash(folder/'restart_flow.dat')==case['endpoint']['restart']['sha256'],
                                          'wall':binary_hash(folder/'surface_flow.vtk')==case['endpoint']['wall_sha256']}
        cases[label]=case
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()) or binary_hash(AUDIT/'analysis.json')!=spec['audit_sha256']:raise ValueError('Source/audit changed')
    if binary_hash(AUDIT/'cfl2/history.csv')!=spec['control_one_update_history_sha256']:raise ValueError('Control probe changed')
    report={'cases':cases,'source_preserved':preserved,'control_one_update_exact':histories.get('r1',[])[:1]==read_history(AUDIT/'cfl2/history.csv'),
            'candidate_promoted':False,'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':spec['limits']+' Global residual changes alone cannot establish where ending residuals occur or a cause.'}
    if len(histories)==2:
        report['candidate_minus_control_final_ten_log_means']={key:sum(r[key] for r in histories['r4'][-10:])/10-sum(r[key] for r in histories['r1'][-10:])/10 for key in ['rms[Rho]','rms[k]','rms[w]','rms[LM_1]','rms[LM_2]']}
        report['force_trace_max_absolute_difference']={key:max(abs(a[key]-b[key]) for a,b in zip(histories['r1'],histories['r4'])) for key in ['CL','CD','CMz']}
        report['wall_candidate_vs_control']=wall_comparison(root/'r1/surface_flow.vtk',root/'r4/surface_flow.vtk')
    (root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['cases','wall_candidate_vs_control']},indent=2))
    return report


if __name__=='__main__':
    import sys
    if sys.argv[1]=='prepare':prepare(sys.argv[2])
    elif sys.argv[1]=='run':campaign(sys.argv[2])
    elif sys.argv[1]=='analyze':analyze(sys.argv[2])
    else:raise ValueError('Expected prepare,run,analyze')
