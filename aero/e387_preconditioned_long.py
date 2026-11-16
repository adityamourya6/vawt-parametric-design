"""Registered301-update serial continuation of the cap80 preconditioned trial.

An external caller must poll monitor() to enforce the five-miss stop rule.
The backend itself enforces the iteration/time bounds and solver failure path.
"""
import gzip
import csv
import io
import json
from pathlib import Path
import shutil
import time
import numpy as np
from aero.e387_cfl_comparison import diagnostics
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison
from aero.su2_wall_probe import read_surface

SOURCE=Path('output/e387_lowmach_linear_probe/20261116/cap80/run')
THREAD_CHECK=Path('output/e387_thread_repeat/20261116/threads4/analysis.json')
PROTECTED=['case.cfg','history.csv','restart_flow.dat','surface_flow.vtk','run.json']


def longest_inner_miss_streak(rows):
    longest=current=0
    for row in rows:
        values=[row[k] for k in ['LinSolRes','LinSolResTurb','LinSolResTrans']]
        if not np.all(np.isfinite(values)): raise ValueError('Nonfinite inner diagnostic')
        current=current+1 if any(v>-6 for v in values) else 0
        longest=max(longest,current)
    return longest


def monitor(folder):
    path=Path(folder)/'history.csv'; text=path.read_text() if path.exists() else ''
    if text and not text.endswith('\n'): text=text[:text.rfind('\n')+1]
    rows=[{k.strip().strip('"'):float(v) for k,v in row.items()} for row in csv.DictReader(io.StringIO(text),skipinitialspace=True)]
    if any(not np.isfinite(v) for row in rows for v in row.values()): raise ValueError('Nonfinite complete history')
    longest=longest_inner_miss_streak(rows)
    return {'complete_records':len(rows),'longest_inner_miss_streak':longest,'stop_required':longest>=5,
            'last':{k:rows[-1][k] for k in ['CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]','Linear_Solver_Iterations','LinSolRes']} if rows else None}


def history_guard(folder):
    """Read-only callback for su2_backend.run(stop_condition=history_guard)."""
    return 'Five consecutive complete records miss an inner target' if monitor(folder)['stop_required'] else None


def analyze(root):
    root=Path(root); folder=root/'run'; spec=json.loads((root/'experiment.json').read_text())
    batch=json.loads((folder/'run.json').read_text())
    error=None
    try: rows=read_history(folder/'history.csv')
    except (ValueError,TypeError,AttributeError,FileNotFoundError) as exc: rows=[]; error=str(exc)
    a,b=options(SOURCE/'case.cfg'),options(folder/'case.cfg')
    differences={k:{'source':a.get(k),'continuation':b.get(k)} for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
    if differences!={'ITER':{'source':'5','continuation':'301'}}: raise ValueError('Unexpected option changes')
    if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_flow.dat']: raise ValueError('Wrong initial state')
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()): raise ValueError('Source modified')
    checkpoint=None; checkpoint_error=None; checks=None; wall_changes=None; yplus=None
    if (folder/'restart_flow.dat').exists():
        try: checkpoint=inspect_restart(folder/'restart_flow.dat',175775)
        except ValueError as exc: checkpoint_error=str(exc)
    if checkpoint and (folder/'surface_flow.vtk').exists():
        _,wall=read_surface(folder/'surface_flow.vtk'); bounds=checkpoint['field_ranges']
        checks={'positive_density':bounds['Density'][0]>0,'positive_energy_density':bounds['Energy'][0]>0,
                'nonnegative_tke':bounds['Turb_Kin_Energy'][0]>=0,'positive_omega':bounds['Omega'][0]>0,
                'positive_transition_reynolds':bounds['LM_Re_t'][0]>0,
                'positive_wall_pressure':bool(np.all(wall['Pressure']>0)),'positive_wall_temperature':bool(np.all(wall['Temperature']>0))}
        wall_changes=wall_comparison(SOURCE/'surface_flow.vtk',folder/'surface_flow.vtk'); yplus=float(wall['Y_Plus'].max())
    report={'batch_status':batch['status'],'completed_updates':len(rows),'full_budget_completed':batch['status']=='batch_completed' and len(rows)==301,
            'source_completed_updates':707,'lineage_completed_updates':707+len(rows),
            'history_parse_error':error,'config_differences':differences,'history_screen':assess(rows),
            'diagnostics':diagnostics(rows) if len(rows)>=20 else None,
            'linear_target_misses':{key:sum(r[key]>-6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
            'flow_linear_iterations_range':[min(r['Linear_Solver_Iterations'] for r in rows),max(r['Linear_Solver_Iterations'] for r in rows)] if rows else None,
            'fixed_cfl_verified':bool(rows) and all(r['Min CFL']==2 and r['Max CFL']==2 for r in rows),
            'restart':checkpoint,'checkpoint_error':checkpoint_error,'state_sign_checks':checks,
            'max_y_plus':yplus,'wall_changes_from_source':wall_changes,'source_preserved':preserved,
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Registered serial cap80 steady pseudo-iteration trial; no physical time, cause, mesh/domain/inflow or experimental qualification. No acceptance thresholds relaxed.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n'); return report


def campaign(destination):
    root=Path(destination); root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/run/mesh.su2\n')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY: raise ValueError('Executable differs')
    original=json.loads((SOURCE.parent/'analysis.json').read_text()); thread_check=json.loads(THREAD_CHECK.read_text())
    if thread_check['selected_threads_for_next_trial']!=1: raise ValueError('Execution decision differs')
    if binary_hash(SOURCE/'restart_flow.dat')!=original['restart']['sha256'] or any(original['linear_target_misses'].values()): raise ValueError('Probe state/targets differ')
    batch=json.loads((SOURCE/'run.json').read_text()); mesh=root/'mesh.su2'
    mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=batch['input_sha256']['mesh.su2']: raise ValueError('Mesh differs')
    spec={'source':str(SOURCE),'source_sha256':{name:binary_hash(SOURCE/name) for name in PROTECTED},
          'thread_decision_sha256':binary_hash(THREAD_CHECK),'executable_sha256':EXPECTED_BINARY,
          'mesh_sha256':binary_hash(mesh),'source_completed_updates':707,'updates':301,'threads':1,
          'cfl':2.,'linear_cap':80,'linear_target':1e-6,'timeout_seconds':5400,
          'hypothesis':'Continue preconditioned serial cap80 trajectory long enough to apply original three100-window screen while verifying target attainment throughout.',
          'budget_rationale':'Five-update serial probe costs13.0624 compute seconds/update.301-step cap is about65.5min at that rate;5400s timeout bounds variation. Actual effort may change.',
          'stop_rule':'301 updates,5400s timeout, solver failure/nonfinite, or observed five consecutive complete records with any inner target missed. Retain aborted evidence; do not change settings during trial.',
          'acceptance':'Original aero.su2_convergence.assess unchanged; full batch/input/checkpoint/wall/inner diagnostics required. No physical/polar release even if numerical history passes.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    config=root/'input.cfg'; config.write_bytes((SOURCE/'case.cfg').read_bytes())
    print('Running301 serial cap80 preconditioned updates from checkpoint707',flush=True)
    start=time.perf_counter()
    try:
        run(EXECUTABLE,config,mesh,root/'run',iterations=301,timeout_s=5400,threads=1,
            restart_source=SOURCE/'restart_flow.dat',iteration_offset=707,history_fields=HISTORY)
    except (ValueError,TypeError,AttributeError) as exc:
        # The backend rejects malformed/nonfinite CSV before emitting run.json.
        # Retain an explicit failed record without laundering its history.
        (root/'run/run.json').write_text(json.dumps({'status':'failed','history_error':str(exc),
            'threads':1,'iteration_offset':707,'executable_sha256':EXPECTED_BINARY,
            'input_sha256':{name:binary_hash(root/'run'/name) for name in ['case.cfg','mesh.su2','restart_input.dat']}},indent=2)+'\n')
    (root/'timing.json').write_text(json.dumps({'process_wall_seconds_including_import_output':time.perf_counter()-start},indent=2)+'\n')
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/'run/mesh.su2.gz')
    report=analyze(root)
    if report['full_budget_completed']:
        from aero.plot_su2_convergence import plot
        plot(root/'run')
    print(json.dumps({k:report[k] for k in ['batch_status','completed_updates','history_screen','linear_target_misses','state_sign_checks']},indent=2))


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
