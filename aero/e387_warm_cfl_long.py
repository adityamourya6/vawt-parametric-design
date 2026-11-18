"""Registered continuous matched-start CFL comparison with retained late states."""
import gzip
import json
from pathlib import Path
import re
import shutil
import time
from aero.e387_nearwall_audit import SOURCE
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_cfl_comparison import diagnostics
from aero.e387_preconditioned_long import history_guard,monitor
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

PILOT=Path('output/e387_warm_cfl_probe/20261117/matched20')
CASES={'cfl2':2.0,'cfl5':5.0}
UPDATES=301


def configuration(text,cfl):
    if cfl not in CASES.values():raise ValueError('Undeclared CFL')
    for key,value in [('CFL_NUMBER',str(cfl)),('ITER',str(UPDATES))]:
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+key)
    return text


def prepare(destination,interrupted=None):
    prior=json.loads((PILOT/'experiment.json').read_text())
    if any(binary_hash(SOURCE/name)!=sha for name,sha in prior['source_sha256'].items()):raise ValueError('Source changed')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    cfg=options(SOURCE/'case.cfg')
    expected={'CFL_NUMBER':'2.0','CFL_ADAPT':'NO','CFL_REDUCTION_TURB':'1.0','LOW_MACH_PREC':'YES',
              'LINEAR_SOLVER_ITER':'80','LINEAR_SOLVER_ERROR':'1E-6',
              'OUTPUT_WRT_FREQ':'100','WRT_RESTART_OVERWRITE':'NO','WRT_SURFACE_OVERWRITE':'NO'}
    if any(cfg.get(k)!=v for k,v in expected.items()):raise ValueError('Unexpected source settings')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/*/mesh.su2\n')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=prior['mesh_sha256']:raise ValueError('Mesh changed')
    spec={'source':str(SOURCE),'source_sha256':prior['source_sha256'],'source_completed_updates':1409,
          'pilot_comparison_sha256':binary_hash(PILOT/'comparison.json'),
          'pilot_history_sha256':{label:binary_hash(PILOT/label/'history.csv') for label in CASES},
          'executable_sha256':EXPECTED_BINARY,'mesh_sha256':binary_hash(mesh),'cases':CASES,
          'updates_each':UPDATES,'timeout_s_each':5400,'threads_each':1,
          'execution_policy':'Two independent one-thread processes may run concurrently; compare numerical histories/linear effort, not serial speedup from concurrent timings.',
          'snapshot_local_indices':[100,200,300],'snapshot_completed_updates':[101,201,301],
          'hypothesis':'CFL 5 may accelerate coupled settling; pilot shows larger evolution but no proof of improved convergence.',
          'acceptance':'Unchanged three100-window history screen plus unchanged inner targets and finite/sign checks. Wall norms are observations, not fitted acceptance thresholds. No physical/polar release.',
          'stop_rule':'Automatic five-consecutive-inner-target-miss/nonfinite or malformed history guard; solver failure; 301 updates; 5400-second operational polling bound.',
          'decision':'If both fail, do not call larger changes or smaller drag an improvement. Preserve evidence and investigate spatial/transition evolution before any further extension.'}
    if interrupted is not None:
        old=Path(interrupted);evidence=json.loads((old/'INTERRUPTION.json').read_text())
        for label,case in evidence['cases'].items():
            for name,sha in case['files_sha256'].items():
                if binary_hash(old/label/name)!=sha:raise ValueError('Interrupted evidence changed')
        spec['interrupted_attempt']={'path':str(old),'evidence_sha256':binary_hash(old/'INTERRUPTION.json'),
            'history_sha256':{label:binary_hash(old/label/'history.csv') for label in CASES},
            'expected_records':{label:case['complete_history_records'] for label,case in evidence['cases'].items()}}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    for label,cfl in CASES.items():
        (root/(label+'_input.cfg')).write_text(configuration((SOURCE/'case.cfg').read_text(),cfl))


def run_branch(destination,label):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text())
    if label not in CASES:raise ValueError('Undeclared case')
    if any(binary_hash(SOURCE/name)!=sha for name,sha in spec['source_sha256'].items()):raise ValueError('Source changed')
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh changed')
    if (root/(label+'_input.cfg')).read_text()!=configuration((SOURCE/'case.cfg').read_text(),CASES[label]):raise ValueError('Prepared configuration changed')
    print(f'Running {label}: continuous {UPDATES} updates from state 1409',flush=True)
    start=time.perf_counter()
    outcome=run(EXECUTABLE,root/(label+'_input.cfg'),root/'mesh.su2',root/label,
                iterations=UPDATES,threads=1,timeout_s=spec['timeout_s_each'],
                restart_source=SOURCE/'restart_flow.dat',iteration_offset=1409,
                history_fields=HISTORY,stop_condition=history_guard)
    (root/label/'timing.json').write_text(json.dumps({'process_wall_seconds_including_import_output':time.perf_counter()-start,
        'limits':spec['execution_policy']},indent=2)+'\n')
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/label/'mesh.su2.gz')
    print(json.dumps({'case':label,'status':outcome['status'],'stop_reason':outcome.get('stop_reason')},indent=2),flush=True)


def analyze(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());cases={}
    if binary_hash(PILOT/'comparison.json')!=spec['pilot_comparison_sha256']:raise ValueError('Pilot changed')
    for label,cfl in CASES.items():
        folder=root/label;batch=json.loads((folder/'run.json').read_text());rows=[];parse_error=None
        try:rows=read_history(folder/'history.csv')
        except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc:parse_error=str(exc)
        if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Start differs')
        actual,source=options(folder/'case.cfg'),options(SOURCE/'case.cfg')
        diff={k:{'source':source.get(k),'branch':actual.get(k)} for k in source.keys()|actual.keys() if source.get(k)!=actual.get(k)}
        expected={'ITER':{'source':'100','branch':'301'}}
        if cfl!=2.0:expected['CFL_NUMBER']={'source':'2.0','branch':str(cfl)}
        if diff!=expected:raise ValueError('Unexpected configuration changes')
        if binary_hash(PILOT/label/'history.csv')!=spec['pilot_history_sha256'][label]:raise ValueError('Pilot history changed')
        pilot=read_history(PILOT/label/'history.csv');prefix=rows[:len(pilot)]==pilot
        complete=batch['status']=='batch_completed' and len(rows)==UPDATES
        indices=sorted(int(p.stem.rsplit('_',1)[1]) for p in folder.glob('restart_flow_*.dat'))
        if complete and indices!=spec['snapshot_local_indices']:raise ValueError('Missing numbered states')
        snapshots=[];errors=[]
        for index in indices:
            try:snapshots.append(snapshot(folder,index,1409))
            except (ValueError,FileNotFoundError) as exc:errors.append({'local_index':index,'error':str(exc)})
        final_equal=None
        if complete and not errors:
            final_equal={'restart':binary_hash(folder/'restart_flow.dat')==snapshots[-1]['restart']['sha256'],
                         'wall':binary_hash(folder/'surface_flow.vtk')==snapshots[-1]['wall_sha256']}
        intervals={f"{a['completed_branch_updates']}_to_{b['completed_branch_updates']}":wall_comparison(folder/a['wall_file'],folder/b['wall_file']) for a,b in zip(snapshots,snapshots[1:])}
        misses={key:sum(r[key]>-6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
        cases[label]={'batch_status':batch['status'],'stop_reason':batch.get('stop_reason'),'parse_error':parse_error,
                     'full_budget_completed':complete,'completed_updates':len(rows),'pilot20_history_exact':prefix,
                     'history_screen':assess(rows),'diagnostics':diagnostics(rows) if len(rows)>=20 else None,
                     'linear_target_misses':misses,
                     'flow_linear_iterations_range':[min(r['Linear_Solver_Iterations'] for r in rows),max(r['Linear_Solver_Iterations'] for r in rows)] if rows else None,
                     'flow_linear_iterations_total':sum(r['Linear_Solver_Iterations'] for r in rows),
                     'fixed_cfl_verified':bool(rows) and all(r['Min CFL']==cfl and r['Max CFL']==cfl for r in rows),
                     'snapshots':snapshots,'snapshot_errors':errors,'wall_intervals':intervals,
                     'base_equals_final_numbered':final_equal,'config_differences':diff,
                     'timing':json.loads((folder/'timing.json').read_text()),'qualified_coefficients':None}
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()):raise ValueError('Source modified')
    interrupted_replay=None
    if 'interrupted_attempt' in spec:
        old=spec['interrupted_attempt'];oldroot=Path(old['path'])
        if binary_hash(oldroot/'INTERRUPTION.json')!=old['evidence_sha256']:raise ValueError('Interrupted audit changed')
        interrupted_replay={}
        for label in CASES:
            if binary_hash(oldroot/label/'history.csv')!=old['history_sha256'][label]:raise ValueError('Interrupted history changed')
            before=read_history(oldroot/label/'history.csv');after=read_history(root/label/'history.csv')
            interrupted_replay[label]={'available_records':len(before),'expected_records':old['expected_records'][label],
                                       'all_records_exact':after[:len(before)]==before}
    report={'cases':cases,'source_preserved':preserved,'interrupted_history_replay':interrupted_replay,'candidate_promoted':False,
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Matched numerical histories only. No physical time, root cause, mesh/domain/inflow/experimental validation, or polar release. Concurrent timings do not establish serial speedup.'}
    (root/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({label:{k:v for k,v in case.items() if k in ['batch_status','completed_updates','pilot20_history_exact','history_screen','linear_target_misses']} for label,case in cases.items()},indent=2))
    return report


if __name__=='__main__':
    import sys
    action,root=sys.argv[1:3]
    if action=='prepare':prepare(root,sys.argv[3] if len(sys.argv)>3 else None)
    elif action=='run':run_branch(root,sys.argv[3])
    elif action=='analyze':analyze(root)
    else:raise ValueError('Expected prepare, run or analyze')
