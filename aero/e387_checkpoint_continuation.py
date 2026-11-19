"""Continuous serial continuation with numbered native/wall checkpoints."""
import gzip
import json
from pathlib import Path
import re
import shutil
import time
import numpy as np
from aero.e387_preconditioned_long import history_guard,PROTECTED
from aero.e387_cfl_comparison import diagnostics
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash,read_history,run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE,EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_preconditioned_long/20261116/block01/run')
POLICY=Path('output/e387_checkpoint_policy/20261116/matched3/analysis.json')
GUARDED=Path('output/e387_checkpoint_policy/20261116/guarded3/analysis.json')


def snapshot(folder,index,source_offset,expected_points=175775):
    native=folder/f'restart_flow_{index:06d}.dat'; wall=folder/f'surface_flow_{index:06d}.vtk'
    restart=inspect_restart(native,expected_points); _,fields=read_surface(wall); bounds=restart['field_ranges']
    checks={'positive_density':bounds['Density'][0]>0,'positive_energy_density':bounds['Energy'][0]>0,
            'nonnegative_tke':bounds['Turb_Kin_Energy'][0]>=0,'positive_omega':bounds['Omega'][0]>0,
            'positive_transition_reynolds':bounds['LM_Re_t'][0]>0,
            'positive_wall_pressure':bool(np.all(fields['Pressure']>0)),'positive_wall_temperature':bool(np.all(fields['Temperature']>0))}
    return {'local_inner_iter':index,'completed_branch_updates':index+1,'completed_lineage_updates':source_offset+index+1,
            'restart_file':native.name,'wall_file':wall.name,'restart':restart,'wall_sha256':binary_hash(wall),
            'state_sign_checks':checks,'max_y_plus':float(fields['Y_Plus'].max())}


def analyze(root):
    root=Path(root);folder=root/'run';spec=json.loads((root/'experiment.json').read_text());batch=json.loads((folder/'run.json').read_text())
    parse_error=None
    try:rows=read_history(folder/'history.csv')
    except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc:rows=[];parse_error=str(exc)
    a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg')
    differences={k:{'source':a.get(k),'continuation':b.get(k)} for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    expected={'OUTPUT_WRT_FREQ':{'source':'500','continuation':'100'},'WRT_RESTART_OVERWRITE':{'source':None,'continuation':'NO'},'WRT_SURFACE_OVERWRITE':{'source':None,'continuation':'NO'}}
    if differences!=expected:raise ValueError('Unexpected non-output setting changes')
    if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']:raise ValueError('Initial state differs')
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()):raise ValueError('Source changed')
    complete=batch['status']=='batch_completed' and len(rows)==301
    indices=sorted(int(p.stem.rsplit('_',1)[1]) for p in folder.glob('restart_flow_*.dat'))
    if complete and indices!=[100,200,300]:raise ValueError('Expected window-end checkpoints missing')
    snapshots=[];errors=[]
    for index in indices:
        try:snapshots.append(snapshot(folder,index,1008))
        except (ValueError,FileNotFoundError) as exc:errors.append({'index':index,'error':str(exc)})
    if complete and errors:raise ValueError('Completed batch has invalid snapshots')
    wall_intervals={}
    for left,right in zip(snapshots,snapshots[1:]):
        wall_intervals[f"{left['completed_branch_updates']}_to_{right['completed_branch_updates']}"]={
            'completed_updates':right['completed_branch_updates']-left['completed_branch_updates'],
            'comparison':wall_comparison(folder/left['wall_file'],folder/right['wall_file'])}
    final_equal=None
    if complete:
        final_equal={'restart':binary_hash(folder/'restart_flow.dat')==snapshots[-1]['restart']['sha256'],
                     'wall':binary_hash(folder/'surface_flow.vtk')==snapshots[-1]['wall_sha256']}
        if not all(final_equal.values()):raise ValueError('Base endpoint differs from numbered copy')
    report={'batch_status':batch['status'],'stop_reason':batch.get('stop_reason'),'history_parse_error':parse_error,
            'full_budget_completed':complete,'completed_updates':len(rows),'source_completed_updates':1008,
            'lineage_completed_updates':1008+len(rows),'config_differences':differences,'history_screen':assess(rows),
            'diagnostics':diagnostics(rows) if len(rows)>=20 else None,
            'linear_target_misses':{key:sum(r[key]>-6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
            'flow_linear_iterations_range':[min(r['Linear_Solver_Iterations'] for r in rows),max(r['Linear_Solver_Iterations'] for r in rows)] if rows else None,
            'fixed_cfl_verified':bool(rows) and all(r['Min CFL']==2 and r['Max CFL']==2 for r in rows),
            'snapshots':snapshots,'snapshot_errors':errors,'wall_intervals':wall_intervals,'base_equals_final_numbered':final_equal,
            'source_preserved':preserved,'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'One continuous serial steady trial. Wall changes are observations without an adopted release threshold; no physical time, cause, mesh/domain/inflow or experimental qualification.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n');return report


def campaign(destination):
    root=Path(destination);root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/run/mesh.su2\n')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY:raise ValueError('Executable differs')
    if not json.loads(POLICY.read_text())['io_policy_verified'] or not json.loads(GUARDED.read_text())['guarded_replay_verified']:raise ValueError('Checkpoint/guard verification missing')
    previous=json.loads((SOURCE.parent/'analysis.json').read_text());batch=json.loads((SOURCE/'run.json').read_text())
    if binary_hash(SOURCE/'restart_flow.dat')!=previous['restart']['sha256'] or any(previous['linear_target_misses'].values()):raise ValueError('Source checkpoint/targets differ')
    mesh=root/'mesh.su2';mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=batch['input_sha256']['mesh.su2']:raise ValueError('Mesh differs')
    spec={'source':str(SOURCE),'source_sha256':{name:binary_hash(SOURCE/name) for name in PROTECTED},
          'policy_sha256':binary_hash(POLICY),'guard_replay_sha256':binary_hash(GUARDED),'executable_sha256':EXPECTED_BINARY,
          'mesh_sha256':binary_hash(mesh),'source_completed_updates':1008,'updates':301,'threads':1,'cfl':2.,'linear_cap':80,
          'linear_target':1e-6,'timeout_seconds':5400,'expected_snapshot_inner_indices':[100,200,300],
          'expected_snapshot_completed_updates':[101,201,301],
          'hypothesis':'Observed damping supports a bounded unchanged-settings continuation; retained window-end checkpoints measure actual final100 wall evolution without split restarts.',
          'acceptance':'Original three100-window history policy unchanged; retain all inner targets and finite/sign diagnostics. Wall norms are observations, not new fitted thresholds. No physical release.',
          'stop_rule':'Automatic guard: five consecutive complete inner-target misses or malformed/nonfinite complete history; also301 updates,5400s timeout or solver failure. Preserve failed evidence.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    text,count=re.subn(r'^OUTPUT_WRT_FREQ\s*=.*$','OUTPUT_WRT_FREQ= 100',(SOURCE/'case.cfg').read_text(),flags=re.MULTILINE)
    if count!=1:raise ValueError('Output frequency missing/duplicated')
    text+='\nWRT_RESTART_OVERWRITE= NO\nWRT_SURFACE_OVERWRITE= NO\n'
    config=root/'input.cfg';config.write_text(text)
    print('Running301 continuous serial updates from1008 with numbered window-end checkpoints',flush=True)
    start=time.perf_counter()
    run(EXECUTABLE,config,mesh,root/'run',iterations=301,threads=1,timeout_s=5400,
        restart_source=SOURCE/'restart_flow.dat',iteration_offset=1008,history_fields=HISTORY,stop_condition=history_guard)
    (root/'timing.json').write_text(json.dumps({'process_wall_seconds_including_import_output':time.perf_counter()-start},indent=2)+'\n')
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/'run/mesh.su2.gz')
    report=analyze(root)
    if report['full_budget_completed']:
        from tools.plot_e387_preconditioned_long import plot
        plot(root)
    print(json.dumps({k:report[k] for k in ['batch_status','completed_updates','history_screen','linear_target_misses','wall_intervals']},indent=2))


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
