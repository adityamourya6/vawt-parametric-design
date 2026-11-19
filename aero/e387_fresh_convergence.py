"""Bounded continuous fresh-start test after the three-update feasibility pilot."""
import gzip
import json
from pathlib import Path
import re
import shutil
import time
from aero.e387_checkpoint_continuation import snapshot
from aero.e387_preconditioned_long import history_guard, monitor
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison

PILOT = Path('output/e387_initialization_probe/20261118/fresh_warm3')
WARM = Path('output/e387_acoustic_cfl_long/20261118/matched301')
INDICES = [50,100,150,200,250,300]


def configuration(text):
    if options_text(text).get('RESTART_SOL') != 'NO': raise ValueError('A freestream configuration is required')
    for key, value in [('ITER','301'),('OUTPUT_WRT_FREQ','50')]:
        text,n = re.subn(r'^'+key+r'\s*=.*$',key+'= '+value,text,flags=re.M)
        if n != 1: raise ValueError('Missing/duplicate '+key)
    return text


def options_text(text):
    values = {}
    for line in text.splitlines():
        line = line.split('%',1)[0].strip()
        if '=' not in line: continue
        k,v = line.split('=',1); k = k.strip(); v = ''.join(v.split())
        if k in values: raise ValueError('Duplicate '+k)
        values[k] = v
    return values


def prepare(destination):
    pilot = json.loads((PILOT/'analysis.json').read_text())
    if not pilot['cases']['fresh']['numerically_feasible']: raise ValueError('Fresh pilot not feasible')
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY: raise ValueError('Executable changed')
    root = Path(destination); root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/run/mesh.su2\n')
    names = ['case.cfg','history.csv','run.json','mesh.su2.gz']
    spec = {'pilot':str(PILOT/'fresh'), 'pilot_sha256':{n:binary_hash(PILOT/'fresh'/n) for n in names},
            'pilot_analysis_sha256':binary_hash(PILOT/'analysis.json'),
            'warm_analysis_sha256':binary_hash(WARM/'analysis.json'),
            'warm_history_sha256':binary_hash(WARM/'cfl20/history.csv'),
            'mesh_sha256':json.loads((PILOT/'fresh/run.json').read_text())['input_sha256']['mesh.su2'],
            'executable_sha256':EXPECTED_BINARY, 'updates':301,'threads':1,'timeout_s':5400,
            'initialization':'Fresh freestream, no restart, iteration offset0. Do not append pilot endpoint.',
            'snapshot_indices':INDICES,'primary_window_endpoint_indices':[100,200,300],
            'hypothesis':'Test whether a continuous fresh start at the feasible CFL20/cap80 settings approaches the original stationarity/residual targets and whether its trajectory differs from the archived warm start.',
            'acceptance':'Original three100-window force/density/transition screen unchanged; exact three-record pilot replay, zero inner-target misses, fixed CFL20, finite/sign saved states, exact final base/numbered identities and protected source hashes.',
            'stop_rule':'Existing five-consecutive-inner-miss/malformed/nonfinite history guard; solver failure,301 updates or5400-second operational limit. Preserve partial evidence; no automatic extension.',
            'limits':'Fresh/warm comparison varies initial state; it is not a common-state speed benchmark or independent accuracy evidence. No physical/polar/optimization release, even if this numerical screen passes.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    (root/'input.cfg').write_text(configuration((PILOT/'fresh/case.cfg').read_text()))
    mesh = root/'mesh.su2'; mesh.write_bytes(gzip.decompress((PILOT/'fresh/mesh.su2.gz').read_bytes()))
    if binary_hash(mesh) != spec['mesh_sha256']: raise ValueError('Mesh changed')


def protected(root):
    spec = json.loads((Path(root)/'experiment.json').read_text())
    checks = {n:binary_hash(PILOT/'fresh'/n)==sha for n,sha in spec['pilot_sha256'].items()}
    checks.update({'pilot_analysis':binary_hash(PILOT/'analysis.json')==spec['pilot_analysis_sha256'],
                   'warm_analysis':binary_hash(WARM/'analysis.json')==spec['warm_analysis_sha256'],
                   'warm_history':binary_hash(WARM/'cfl20/history.csv')==spec['warm_history_sha256']})
    if not all(checks.values()): raise ValueError('Protected source changed')
    return checks


def run_study(destination):
    root = Path(destination); spec = json.loads((root/'experiment.json').read_text()); protected(root)
    if binary_hash(EXECUTABLE)!=spec['executable_sha256'] or binary_hash(root/'mesh.su2')!=spec['mesh_sha256']:
        raise ValueError('Executable/mesh changed')
    if (root/'input.cfg').read_text()!=configuration((PILOT/'fresh/case.cfg').read_text()): raise ValueError('Prepared settings changed')
    start = time.perf_counter()
    r = run(EXECUTABLE,root/'input.cfg',root/'mesh.su2',root/'run',iterations=301,threads=1,
            timeout_s=5400,history_fields=HISTORY,stop_condition=history_guard)
    (root/'timing.json').write_text(json.dumps({'wall_seconds_including_import_output':time.perf_counter()-start},indent=2)+'\n')
    shutil.copyfile(PILOT/'fresh/mesh.su2.gz',root/'run/mesh.su2.gz')
    print(json.dumps({'status':r['status'],'history_rows':r['history_rows'],'stop_reason':r.get('stop_reason')},indent=2),flush=True)


def checkpoint(destination,index):
    root = Path(destination); folder = root/'run'; protected(root)
    if index not in INDICES: raise ValueError('Undeclared snapshot index')
    for old in root.glob('verified_*/verification.json'):
        state = json.loads(old.read_text())['state']
        if binary_hash(folder/state['restart_file'])!=state['restart']['sha256'] or binary_hash(folder/state['wall_file'])!=state['wall_sha256']:
            raise ValueError('Earlier saved state changed')
    count = monitor(folder)['complete_records']
    if count < index+2 and not (index==300 and count==301 and (folder/'run.json').exists()):
        raise ValueError('Wait for snapshot output to finish')
    state = snapshot(folder,index,0)
    if not all(state['state_sign_checks'].values()): raise ValueError('Snapshot sign checks fail')
    out = root/f'verified_{index:06d}'; out.mkdir(exist_ok=False)
    history = out/'history.csv'; history.write_bytes(b''.join((folder/'history.csv').read_bytes().splitlines(keepends=True)[:index+2]))
    rows = read_history(history)
    if [v['Inner_Iter'] for v in rows]!=list(range(index+1)) or rows[:3]!=read_history(PILOT/'fresh/history.csv'):
        raise ValueError('Frozen history/pilot mismatch')
    misses = {k:sum(v[k]>-6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
    r = {'state':state,'history_sha256':binary_hash(history),'linear_target_misses':misses,
         'protected':protected(root),'aerodynamic_validated':False,'qualified_coefficients':None}
    (out/'verification.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({'index':index,'updates':index+1,'inner_misses':misses},indent=2))


def analyze(destination):
    root = Path(destination); folder = root/'run'; spec = json.loads((root/'experiment.json').read_text())
    batch = json.loads((folder/'run.json').read_text()); parse_error = None
    try: rows = read_history(folder/'history.csv')
    except (ValueError,FileNotFoundError,TypeError,AttributeError) as exc: rows=[]; parse_error=str(exc)
    a,b = options(PILOT/'fresh/case.cfg'),options(folder/'case.cfg')
    if {k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}!={'ITER','OUTPUT_WRT_FREQ'}: raise ValueError('Unexpected pilot-to-run option changes')
    wa = options(WARM/'cfl20/case.cfg')
    if {k for k in wa.keys()|b.keys() if wa.get(k)!=b.get(k)}!={'RESTART_SOL'}: raise ValueError('Unexpected warm-to-fresh option changes')
    if (folder/'restart_input.dat').exists() or batch['restart'] is not None or batch['iteration_offset']!=0:
        raise ValueError('Unexpected native input/offset in freestream run')
    complete = batch['status']=='batch_completed' and len(rows)==301
    states=[]; errors=[]
    indices = sorted(int(p.stem.rsplit('_',1)[1]) for p in folder.glob('restart_flow_*.dat'))
    for index in indices:
        try: states.append(snapshot(folder,index,0))
        except (ValueError,FileNotFoundError) as exc: errors.append({'index':index,'error':str(exc)})
    primary = {s['local_inner_iter']:s for s in states}; wall={}; same=None
    for left,right in [(100,200),(200,300)]:
        if left in primary and right in primary: wall[f'{left+1}_to_{right+1}']=wall_comparison(folder/primary[left]['wall_file'],folder/primary[right]['wall_file'])
    if complete and 300 in primary:
        same={'restart':binary_hash(folder/'restart_flow.dat')==primary[300]['restart']['sha256'],
              'wall':binary_hash(folder/'surface_flow.vtk')==primary[300]['wall_sha256']}
    misses = {k:sum(v[k]>-6 for v in rows) for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
    prefix = rows[:3]==read_history(PILOT/'fresh/history.csv')
    fixed = bool(rows) and all(v['Min CFL']==20 and v['Max CFL']==20 for v in rows)
    consecutive = bool(rows) and [v['Inner_Iter'] for v in rows]==list(range(len(rows)))
    screen = assess(rows)
    checks = bool(complete and consecutive and prefix and fixed and indices==INDICES and not errors
                  and all(all(s['state_sign_checks'].values()) for s in states) and same and all(same.values()) and not any(misses.values()))
    r = {'batch_status':batch['status'],'stop_reason':batch.get('stop_reason'),'completed_updates':len(rows),
         'full_budget_completed':complete,'history_parse_error':parse_error,'pilot3_exact':prefix,
         'consecutive_history':consecutive,'fixed_cfl_verified':fixed,'linear_target_misses':misses,
         'flow_linear_iteration_range':[min(v['Linear_Solver_Iterations'] for v in rows),max(v['Linear_Solver_Iterations'] for v in rows)] if rows else None,
         'snapshots':states,'snapshot_errors':errors,'wall_intervals':wall,'base_equals_final_numbered':same,
         'limited_numerical_checks_passed':checks,'history_screen':screen,
         'combined_numerical_screen_passed':bool(checks and screen['steady_history_screen_passed']),
         'warm_history_screen':json.loads((WARM/'analysis.json').read_text())['cases']['cfl20']['history_screen'],
         'protected':protected(root),'timing':json.loads((root/'timing.json').read_text()),
         'candidate_promoted':False,'qualified_coefficients':None,'aerodynamic_validated':False,
         'actual_design_eligible':False,'limits':spec['limits']}
    (root/'analysis.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['batch_status','completed_updates','pilot3_exact','linear_target_misses','combined_numerical_screen_passed']},indent=2))
    return r


if __name__=='__main__':
    import sys
    if sys.argv[1]=='checkpoint': checkpoint(sys.argv[2],int(sys.argv[3]))
    else: {'prepare':prepare,'run':run_study,'analyze':analyze}[sys.argv[1]](sys.argv[2])
