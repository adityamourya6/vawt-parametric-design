"""Five-update cap80 probe of the preconditioned system from the same702 start."""
import gzip
import json
from pathlib import Path
import re
import shutil
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_continuation_report import options
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY

CONTROL = Path('output/e387_lowmach_comparison/20261116/matched100/on')


def campaign(destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/run/mesh.su2\n')
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY: raise ValueError('Executable differs')
    previous = json.loads((CONTROL/'run.json').read_text())
    protected = {name: binary_hash(CONTROL/name) for name in ['case.cfg','history.csv','restart_input.dat','restart_flow.dat']}
    if protected['restart_input.dat'] != previous['input_sha256']['restart_input.dat']: raise ValueError('Initial state differs')
    spec = {'source_completed_updates': 702, 'updates': 5, 'cap': 80, 'control_cap': 20,
            'control': str(CONTROL), 'control_sha256': protected, 'executable_sha256': EXPECTED_BINARY,
            'mesh_sha256': previous['input_sha256']['mesh.su2'], 'threads': 1, 'timeout_seconds': 300,
            'hypothesis': 'All100 preconditioned cap20 flow solves miss1e-6; test whether a bounded cap80 recovers that same target over five matched-start updates.',
            'limits': 'Cap80 is a computational bound, not guaranteed sufficient. Compare only first five cap20 records. No convergence, trajectory fidelity or physical validation follows.'}
    (root/'experiment.json').write_text(json.dumps(spec, indent=2)+'\n')
    mesh = root/'mesh.su2'; mesh.write_bytes(gzip.decompress((CONTROL/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh) != spec['mesh_sha256']: raise ValueError('Mesh differs')
    text, count = re.subn(r'^LINEAR_SOLVER_ITER\s*=.*$', 'LINEAR_SOLVER_ITER= 80', (CONTROL/'case.cfg').read_text(), flags=re.MULTILINE)
    if count != 1: raise ValueError('Missing/duplicate linear cap')
    cfg = root/'input.cfg'; cfg.write_text(text)
    print('Running five cap80 updates from the identical702-update state, LOW_MACH_PREC=YES', flush=True)
    batch = run(EXECUTABLE, cfg, mesh, root/'run', iterations=5, timeout_s=300, threads=1,
                restart_source=CONTROL/'restart_input.dat', iteration_offset=702, history_fields=HISTORY)
    shutil.copyfile(CONTROL/'mesh.su2.gz', root/'run/mesh.su2.gz')
    if batch['status'] != 'batch_completed': raise RuntimeError('Probe failed; retain evidence')
    rows = read_history(root/'run/history.csv'); control = read_history(CONTROL/'history.csv')[:5]
    if len(rows) != 5: raise ValueError('Incomplete probe')
    a,b = options(CONTROL/'case.cfg'), options(root/'run/case.cfg')
    differences = {k: {'control': a.get(k), 'probe': b.get(k)} for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
    if set(differences) != {'ITER','LINEAR_SOLVER_ITER'}: raise ValueError('Coupled settings changed')
    keys = ['CL','CD','CMz','rms[Rho]','rms[LM_1]','rms[LM_2]','Linear_Solver_Iterations','LinSolRes','LinSolResTurb','LinSolResTrans']
    report = {'config_differences': differences, 'matched_records': [{key: {'cap20': a[key], 'cap80': b[key]} for key in keys} for a,b in zip(control,rows)],
              'linear_target_misses': {key: sum(r[key] > -6 for r in rows) for key in ['LinSolRes','LinSolResTurb','LinSolResTrans']},
              'restart': inspect_restart(root/'run/restart_flow.dat', 175775), 'history_screen': assess(rows),
              'source_preserved': {name: binary_hash(CONTROL/name) == sha for name,sha in protected.items()},
              'qualified_coefficients': None, 'aerodynamic_validated': False, 'actual_design_eligible': False,
              'limits': spec['limits']}
    if not all(report['source_preserved'].values()): raise ValueError('Control modified')
    (root/'analysis.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({'linear_target_misses': report['linear_target_misses'], 'flow_iterations': [r['Linear_Solver_Iterations'] for r in rows], 'flow_log_residuals': [r['LinSolRes'] for r in rows]}, indent=2))


if __name__ == '__main__':
    import sys
    campaign(sys.argv[1])
