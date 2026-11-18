"""Bounded high-CFL feasibility following the verified spectral reconstruction."""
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

SOURCE=Path('output/e387_flow_update_probe/20261118/matched3/limit02')
AUDIT=Path('output/e387_spectral_reconstruction/20261118/verified1733/analysis.json')
CASES={'cfl2':2.0,'cfl20':20.0}


def configuration(text,cfl):
    if cfl not in CASES.values():raise ValueError('Undeclared flow CFL')
    for key,value in {'ITER':'10','CFL_NUMBER':str(cfl),'OUTPUT_FILES':'(RESTART, SURFACE_PARAVIEW_ASCII)'}.items():
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+key)
    return text


def prepare(destination):
    audit=json.loads(AUDIT.read_text());prior=json.loads((SOURCE.parent/'analysis.json').read_text())
    if not audit['runtime_reconstruction_passed']:raise ValueError('Verified spectral reconstruction required')
    if binary_hash(SOURCE/'restart_flow.dat')!=prior['cases']['limit02']['endpoint']['restart']['sha256']:raise ValueError('Source endpoint changed')
    cfg=options(SOURCE/'case.cfg')
    if any(cfg.get(k)!=v for k,v in {'CFL_NUMBER':'2.0','CFL_ADAPT':'NO','CFL_REDUCTION_TURB':'1.0','MAX_UPDATE_FLOW':'0.2','LINEAR_SOLVER_ITER':'80','LINEAR_SOLVER_ERROR':'1E-6'}.items()):raise ValueError('Source settings changed')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False);(root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    expected=json.loads((SOURCE/'run.json').read_text())['input_sha256']['mesh.su2']
    if binary_hash(mesh)!=expected:raise ValueError('Mesh differs')
    spec={'source':str(SOURCE),'source_completed_updates':1733,'cases':CASES,'updates_each':10,'threads':1,'timeout_s_each':600,
        'source_sha256':{name:binary_hash(SOURCE/name) for name in ['case.cfg','restart_flow.dat','surface_flow.vtk','history.csv','run.json','mesh.su2.gz']},
        'audit_sha256':binary_hash(AUDIT),'mesh_sha256':expected,'executable_sha256':EXPECTED_BINARY,
        'hypothesis':'Acoustic/convective step selection motivates a bounded tenfold flow-CFL increase; test linear headroom/finite states before a longer acceleration experiment.',
        'acceptance':'All10 updates finite, zero inner-target misses, valid finite/sign native/wall endpoints, common start and sole paired flow-CFL change. Any miss/incomplete endpoint rejects candidate numerical feasibility.',
        'stop_rule':'Existing five-consecutive-inner-target-miss/nonfinite-history guard, solver failure,10 updates or600-second operational polling bound.',
        'limits':'Flow CFL also changes coupled scalar stepping at factor1. This is numerical feasibility, not physical time, convergence speedup, aerodynamic validation or a root-cause proof.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    for label,cfl in CASES.items():(root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),cfl))


def campaign(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh changed')
    for label,cfl in CASES.items():
        if any(binary_hash(SOURCE/name)!=sha for name,sha in spec['source_sha256'].items()):raise ValueError('Source changed')
        if (root/(label+'_input.cfg')).read_text()!=configuration((SOURCE/'case.cfg').read_text(),cfl):raise ValueError('Prepared input changed')
        print('Running10 bounded updates: '+label,flush=True)
        result=run(EXECUTABLE,root/(label+'_input.cfg'),root/'mesh.su2',root/label,iterations=10,threads=1,timeout_s=600,
            restart_source=SOURCE/'restart_flow.dat',iteration_offset=1733,history_fields=HISTORY,stop_condition=history_guard)
        shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz');print(label+': '+result['status'],flush=True)
    return analyze(root)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());cases={};histories={}
    for label,cfl in CASES.items():
        folder=root/label;batch=json.loads((folder/'run.json').read_text());error=None
        try:rows=read_history(folder/'history.csv')
        except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc:rows=[];error=str(exc)
        histories[label]=rows
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Initial state differs')
        a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg');changes={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
        expected={'ITER','OUTPUT_FILES'}|({'CFL_NUMBER'} if cfl!=2 else set())
        if changes!=expected:raise ValueError('Unexpected source-setting changes')
        misses={key:sum(v[key]>-6 for v in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
        c={'batch_status':batch['status'],'stop_reason':batch.get('stop_reason'),'history_error':error,'records':len(rows),
           'linear_target_misses':misses,'history_screen':assess(rows),'endpoint':None,'endpoint_error':None,
           'numerically_feasible':False,'qualified_coefficients':None,
           'flow_linear_iteration_range':[min(v['Linear_Solver_Iterations'] for v in rows),max(v['Linear_Solver_Iterations'] for v in rows)] if rows else None,
           'diagnostics':diagnostics(rows,window=5) if len(rows)>=10 else None}
        if batch['status']=='batch_completed' and len(rows)==10:
            if not all(v['Min CFL']==cfl and v['Max CFL']==cfl for v in rows):raise ValueError('Wrong runtime CFL')
            try:
                state=snapshot(folder,9,1733);c['endpoint']=state
                c['base_equals_numbered']={'restart':binary_hash(folder/'restart_flow.dat')==state['restart']['sha256'],'wall':binary_hash(folder/'surface_flow.vtk')==state['wall_sha256']}
                c['numerically_feasible']=not any(misses.values()) and all(state['state_sign_checks'].values()) and all(c['base_equals_numbered'].values())
            except (ValueError,FileNotFoundError) as exc:c['endpoint_error']=str(exc)
        cases[label]=c
    a,b=options(root/'cfl2/case.cfg'),options(root/'cfl20/case.cfg');diff={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    if diff!={'CFL_NUMBER'}:raise ValueError('Unexpected paired changes')
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()) or binary_hash(AUDIT)!=spec['audit_sha256']:raise ValueError('Source/audit changed')
    report={'cases':cases,'source_preserved':preserved,'candidate_promoted':False,'qualified_coefficients':None,
        'aerodynamic_validated':False,'actual_design_eligible':False,'limits':spec['limits']}
    if all(histories.values()):report['initial_dt_candidate_over_control']={key:histories['cfl20'][0][key]/histories['cfl2'][0][key] for key in ['Min DT','Max DT']}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'cases':{label:{k:c[k] for k in ['batch_status','records','linear_target_misses','numerically_feasible','flow_linear_iteration_range']} for label,c in cases.items()},'initial_dt_ratio':report.get('initial_dt_candidate_over_control')},indent=2));return report


if __name__=='__main__':
    import sys
    if sys.argv[1]=='prepare':prepare(sys.argv[2])
    elif sys.argv[1]=='run':campaign(sys.argv[2])
    elif sys.argv[1]=='analyze':analyze(sys.argv[2])
    else:raise ValueError('Expected prepare,run,analyze')
