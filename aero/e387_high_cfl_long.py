"""Registered continuous301-update CFL200 stationarity trial, no physical release."""
import csv
import gzip
import io
import json
from pathlib import Path
import re
import shutil
import time
from aero.e387_high_cfl_probe import SOURCE
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_fresh_convergence import options_text
from aero.e387_preconditioned_long import history_guard,monitor
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

PILOT=Path('output/e387_high_cfl_probe/20261119/matched10')
INDICES=[50,100,150,200,250,300]


def configuration(text):
    cfg=options_text(text)
    for key,value in {'CFL_NUMBER':'200.0','CFL_ADAPT':'NO','LINEAR_SOLVER_ITER':'200',
                      'LINEAR_SOLVER_ERROR':'1E-6','LINEAR_SOLVER_PREC':'LU_SGS','RESTART_SOL':'YES'}.items():
        if cfg.get(key)!=value:raise ValueError('Unexpected pilot setting: '+key)
    for key,value in [('ITER','301'),('OUTPUT_WRT_FREQ','50')]:
        text,n=re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n!=1:raise ValueError('Missing/duplicate '+key)
    return text


def study_guard(folder):
    reason=history_guard(folder)
    if reason:return reason
    if monitor(folder)['complete_records']>=10:
        lines=(Path(folder)/'history.csv').read_text().splitlines(keepends=True)[:11]
        rows=[{k.strip().strip('"'):float(v) for k,v in row.items()}
              for row in csv.DictReader(io.StringIO(''.join(lines)),skipinitialspace=True)]
        if rows!=read_history(PILOT/'cfl200/history.csv'):return 'Pilot ten-record replay mismatch; integrity stop'
    return None


def prepare(destination):
    previous=json.loads((PILOT/'analysis.json').read_text());pilot=json.loads((PILOT/'experiment.json').read_text())
    if not previous['candidate_feasible']:raise ValueError('Pilot candidate not feasible')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable changed')
    for n,sha in pilot['source_sha256'].items():
        if binary_hash(SOURCE/n)!=sha:raise ValueError('Original source changed')
    root=Path(destination);root.mkdir(parents=True,exist_ok=False);(root/'.gitignore').write_text('mesh.su2\n')
    names=['analysis.json','experiment.json','cfl200/case.cfg','cfl200/history.csv','cfl200/run.json','tagged_sources.json']
    spec={'source':str(SOURCE),'source_completed_updates':301,'source_sha256':pilot['source_sha256'],
          'source_analysis_sha256':pilot['source_analysis_sha256'],
          'pilot_sha256':{n:binary_hash(PILOT/n) for n in names},
          'executable_sha256':EXPECTED_BINARY,'mesh_sha256':pilot['mesh_sha256'],
          'updates':301,'threads':1,'timeout_s':10800,'snapshot_indices':INDICES,
          'primary_window_endpoint_indices':[100,200,300],
          'hypothesis':'Test whether feasible CFL200/cap200 reaches the unchanged force/density/transition stationarity screen over301 continuous updates, rather than merely producing larger changes in ten updates.',
          'initialization':'Restart from the original protected fresh301 state; do not append the ten-update pilot endpoint. Ending lineage602 if complete.',
          'acceptance':'Original three100-window force/density/transition screen plus zero inner misses, exact ten-record pilot replay, fixed CFL200, finite/sign saved native/wall states, exact final base/numbered identities and unchanged source hashes.',
          'stop_rule':'Existing five-consecutive-inner-miss/nonfinite/malformed guard, automatic ten-record pilot mismatch integrity stop, solver failure,301 updates or10800 seconds. Preserve partial evidence and all rejection reasons; no automatic extension.',
          'cost_estimate':'Short pilot suggests about99 minutes for301 updates, not a predicted time to convergence; actual effort/load may change. Three-hour operational limit is a safety bound.',
          'limits':'One continuous candidate trial, no long matched-control timing comparison. Neither a physical-time run, a convergence-speedup proof, independent accuracy validation nor permission to release polars.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    (root/'input.cfg').write_text(configuration((PILOT/'cfl200/case.cfg').read_text()))
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']:raise ValueError('Mesh changed')


def protected(destination):
    spec=json.loads((Path(destination)/'experiment.json').read_text())
    checks={'source/'+n:binary_hash(SOURCE/n)==sha for n,sha in spec['source_sha256'].items()}
    checks.update({'pilot/'+n:binary_hash(PILOT/n)==sha for n,sha in spec['pilot_sha256'].items()})
    checks['source_analysis']=binary_hash(SOURCE.parent/'analysis.json')==spec['source_analysis_sha256']
    if not all(checks.values()):raise ValueError('Protected source/pilot changed')
    return checks


def run_study(destination):
    root=Path(destination);spec=json.loads((root/'experiment.json').read_text());protected(root)
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:raise ValueError('Executable/mesh changed')
    if (root/'input.cfg').read_text()!=configuration((PILOT/'cfl200/case.cfg').read_text()):raise ValueError('Prepared settings changed')
    start=time.perf_counter()
    result=run(EXECUTABLE,root/'input.cfg',root/'mesh.su2',root/'run',iterations=301,threads=1,timeout_s=10800,
               restart_source=SOURCE/'restart_flow.dat',iteration_offset=301,history_fields=HISTORY,stop_condition=study_guard)
    (root/'timing.json').write_text(json.dumps({'seconds_including_import_output':time.perf_counter()-start},indent=2)+'\n')
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/'run/mesh.su2.gz')
    print(json.dumps({'status':result['status'],'history_rows':result['history_rows'],'stop_reason':result.get('stop_reason')},indent=2),flush=True)


def checkpoint(destination,index):
    root=Path(destination);folder=root/'run';protected(root)
    if index not in INDICES:raise ValueError('Unregistered checkpoint')
    for p in root.glob('verified_[0-9][0-9][0-9][0-9][0-9][0-9]/verification.json'):
        s=json.loads(p.read_text())['state']
        if binary_hash(folder/s['restart_file'])!=s['restart']['sha256'] or binary_hash(folder/s['wall_file'])!=s['wall_sha256']:raise ValueError('Earlier saved state changed')
    count=monitor(folder)['complete_records']
    if count<index+2 and not(index==300 and count==301 and (folder/'run.json').exists()):raise ValueError('Wait for complete snapshot')
    state=snapshot(folder,index,301)
    if not all(state['state_sign_checks'].values()):raise ValueError('Snapshot sign check failed')
    out=root/f'verified_{index:06d}';out.mkdir(exist_ok=False)
    frozen=out/'history.csv';frozen.write_bytes(b''.join((folder/'history.csv').read_bytes().splitlines(keepends=True)[:index+2]))
    rows=read_history(frozen)
    if [v['Inner_Iter'] for v in rows]!=list(range(index+1)) or rows[:10]!=read_history(PILOT/'cfl200/history.csv'):raise ValueError('Frozen history/pilot mismatch')
    misses={k:sum(v[k]>-6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
    result={'state':state,'frozen_history_sha256':binary_hash(frozen),'inner_misses':misses,
            'protected':protected(root),'aerodynamic_validated':False,'qualified_coefficients':None}
    (out/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'checkpoint':index,'updates':index+1,'lineage':301+index+1,'inner_misses':misses},indent=2))


def analyze(destination):
    root=Path(destination);folder=root/'run';batch=json.loads((folder/'run.json').read_text());error=None
    try:rows=read_history(folder/'history.csv')
    except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc:rows=[];error=str(exc)
    a,b=options(PILOT/'cfl200/case.cfg'),options(folder/'case.cfg')
    if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}!={'ITER','OUTPUT_WRT_FREQ'}:raise ValueError('Unexpected pilot-to-study settings')
    spec=json.loads((root/'experiment.json').read_text())
    if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Wrong native start')
    complete=batch['status']=='batch_completed' and len(rows)==301;states=[];errors=[];wall={};same=None
    indices=sorted(int(p.stem.rsplit('_',1)[1]) for p in folder.glob('restart_flow_*.dat'))
    for index in indices:
        try:states.append(snapshot(folder,index,301))
        except (ValueError,FileNotFoundError) as exc:errors.append({'index':index,'error':str(exc)})
    primary={s['local_inner_iter']:s for s in states}
    for left,right in [(100,200),(200,300)]:
        if left in primary and right in primary:wall[f'{left+1}_to_{right+1}']=wall_comparison(folder/primary[left]['wall_file'],folder/primary[right]['wall_file'])
    if complete and 300 in primary:
        same={'restart':binary_hash(folder/'restart_flow.dat')==primary[300]['restart']['sha256'],'wall':binary_hash(folder/'surface_flow.vtk')==primary[300]['wall_sha256']}
    misses={k:sum(v[k]>-6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
    replay=rows[:10]==read_history(PILOT/'cfl200/history.csv')
    fixed=bool(rows) and all(v['Min CFL']==200 and v['Max CFL']==200 for v in rows)
    consecutive=bool(rows) and [v['Inner_Iter'] for v in rows]==list(range(len(rows)))
    limited=bool(complete and indices==INDICES and not errors and replay and fixed and consecutive and all(all(s['state_sign_checks'].values()) for s in states) and same and all(same.values()) and not any(misses.values()))
    screen=assess(rows)
    r={'batch_status':batch['status'],'stop_reason':batch.get('stop_reason'),'completed_updates':len(rows),'full_budget_completed':complete,
       'history_error':error,'consecutive_history':consecutive,'pilot10_exact':replay,'fixed_cfl_verified':fixed,'inner_misses':misses,
       'flow_linear_range':[min(v['Linear_Solver_Iterations'] for v in rows),max(v['Linear_Solver_Iterations'] for v in rows)] if rows else None,
       'snapshots':states,'snapshot_errors':errors,'wall_intervals':wall,'base_equals_final_numbered':same,
       'limited_numerical_checks_passed':limited,'history_screen':screen,'combined_numerical_screen_passed':bool(limited and screen['steady_history_screen_passed']),
       'protected':protected(root),'timing':json.loads((root/'timing.json').read_text()),'qualified_coefficients':None,
       'candidate_promoted':False,'aerodynamic_validated':False,'actual_design_eligible':False,'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['batch_status','completed_updates','pilot10_exact','inner_misses','combined_numerical_screen_passed']},indent=2))
    return r


if __name__=='__main__':
    import sys
    if sys.argv[1]=='checkpoint':checkpoint(sys.argv[2],int(sys.argv[3]))
    else:{'prepare':prepare,'run':run_study,'analyze':analyze}[sys.argv[1]](sys.argv[2])
