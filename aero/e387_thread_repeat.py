"""Bounded four-thread replay against the saved five-update serial trajectory."""
import gzip
import json
from pathlib import Path
import re
import shutil
import numpy as np
from aero.e387_measured_convergence import inspect_restart, FIELDS
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY

SOURCE = Path('output/e387_lowmach_linear_probe/20261116/cap80/run')
PROTECTED = ['case.cfg','history.csv','restart_input.dat','restart_flow.dat','surface_flow.vtk','run.json','solver.log']


def compare(root):
    root=Path(root); spec=json.loads((root/'experiment.json').read_text()); folder=root/'run'
    batch=json.loads((folder/'run.json').read_text()); rows=read_history(folder/'history.csv'); serial=read_history(SOURCE/'history.csv')
    if batch['status']!='batch_completed' or len(rows)!=5 or len(serial)!=5: raise ValueError('Incomplete repeat')
    if options(folder/'case.cfg')!=options(SOURCE/'case.cfg'): raise ValueError('Effective options differ')
    if binary_hash(folder/'restart_input.dat')!=spec['source_sha256']['restart_input.dat']: raise ValueError('Initial state differs')
    endpoint=inspect_restart(folder/'restart_flow.dat',175775); inspect_restart(SOURCE/'restart_flow.dat',175775)
    a=np.frombuffer((SOURCE/'restart_flow.dat').read_bytes(),dtype='<f8',offset=350,count=1757750).reshape(-1,10)
    b=np.frombuffer((folder/'restart_flow.dat').read_bytes(),dtype='<f8',offset=350,count=1757750).reshape(-1,10)
    if not np.array_equal(a[:,:2],b[:,:2]): raise ValueError('Coordinate/order mismatch')
    state={key:float(np.max(np.abs(b[:,i]-a[:,i]))/max(np.max(np.abs(a[:,i])),1e-30)) for i,key in enumerate(FIELDS) if i>=2}
    forces={key:max(abs(x[key]-y[key])/max(abs(y[key]),.001) for x,y in zip(rows,serial)) for key in ['CL','CD','CMz']}
    residuals={key:max(abs(x[key]-y[key]) for x,y in zip(rows,serial)) for key in ['rms[Rho]','rms[LM_1]','rms[LM_2]']}
    misses={key:sum(r[key]>-6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']}
    preserved={name:binary_hash(SOURCE/name)==sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()): raise ValueError('Source modified')
    passed=all(v<=spec['state_max_scaled_tolerance'] for v in state.values()) and all(v<=spec['force_scaled_tolerance'] for v in forces.values()) and all(v<=spec['residual_log_tolerance'] for v in residuals.values()) and not any(misses.values())
    def compute_time(path):
        hit=re.search(r'Compute Time \(s\):\s*([0-9.]+)',path.read_text(errors='replace'))
        return float(hit.group(1)) if hit else None
    report={'thread_repeat_passed':bool(passed),'state_max_scaled_differences':state,'force_max_scaled_differences':forces,
            'residual_max_log_differences':residuals,'linear_target_misses':misses,'restart':endpoint,
            'source_preserved':preserved,'compute_seconds':{'cached_serial':compute_time(SOURCE/'solver.log'),'four_thread':compute_time(folder/'solver.log')},
            'selected_threads_for_next_trial':4 if passed else 1,
            'qualified_coefficients':None,'aerodynamic_validated':False,'actual_design_eligible':False,
            'limits':'Five-update execution reproducibility only, not bitwise equivalence or longer-trajectory guarantee. Timing is cached-vs-current diagnostic, not controlled hardware speedup at fixed physical accuracy.'}
    (root/'analysis.json').write_text(json.dumps(report,indent=2)+'\n'); return report


def campaign(destination):
    root=Path(destination); root.mkdir(parents=True,exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/run/mesh.su2\n')
    if binary_hash(EXECUTABLE)!=EXPECTED_BINARY: raise ValueError('Executable differs')
    batch=json.loads((SOURCE/'run.json').read_text()); original=json.loads((SOURCE.parent/'analysis.json').read_text())
    if binary_hash(SOURCE/'restart_flow.dat')!=original['restart']['sha256']: raise ValueError('Saved state differs')
    spec={'source':str(SOURCE),'source_sha256':{name:binary_hash(SOURCE/name) for name in PROTECTED},
          'mesh_sha256':batch['input_sha256']['mesh.su2'],'executable_sha256':EXPECTED_BINARY,'updates':5,'threads':4,
          'source_initial_updates':702,'timeout_seconds':300,'state_max_scaled_tolerance':1e-7,'force_scaled_tolerance':1e-7,'residual_log_tolerance':1e-5,
          'hypothesis':'Check whether four-thread execution preserves the saved serial five-update result within declared floating-point tolerances before accelerating the long trial.',
          'normalization':'State max absolute difference / max absolute serial field (floor1e-30); force per-record relative difference with0.001 floor; residual absolute log10 difference.',
          'decision':'Use four threads only if every declared comparison passes and all recorded inner targets pass. No physical qualification follows.'}
    (root/'experiment.json').write_text(json.dumps(spec,indent=2)+'\n')
    mesh=root/'mesh.su2'; mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh)!=spec['mesh_sha256']: raise ValueError('Mesh differs')
    print('Running five-update four-thread repeat against saved serial result',flush=True)
    run(EXECUTABLE,SOURCE/'case.cfg',mesh,root/'run',iterations=5,timeout_s=300,threads=4,
        restart_source=SOURCE/'restart_input.dat',iteration_offset=702,history_fields=HISTORY)
    shutil.copyfile(SOURCE/'mesh.su2.gz',root/'run/mesh.su2.gz')
    print(json.dumps(compare(root),indent=2))


if __name__=='__main__':
    import sys
    campaign(sys.argv[1])
