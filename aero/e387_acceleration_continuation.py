"""Bounded unchanged-CFL2 continuation; numerical completion is not validation."""
import gzip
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

SOURCE = Path('output/e387_acceleration/20261116/cfl2/cfl2')
PROTECTED = ['case.cfg', 'history.csv', 'restart_flow.dat', 'surface_flow.vtk', 'run.json']


def analyze(root):
    root = Path(root); folder = root/'run'
    spec = json.loads((root/'experiment.json').read_text())
    batch = json.loads((folder/'run.json').read_text()); rows = read_history(folder/'history.csv')
    if batch['status'] != 'batch_completed' or len(rows) != spec['updates']:
        raise ValueError('Incomplete continuation; retain failure evidence')
    a, b = options(SOURCE/'case.cfg'), options(folder/'case.cfg')
    differences = {k: {'source': a.get(k), 'continuation': b.get(k)} for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
    if set(differences) != {'ITER'} or b['ITER'] != '301':
        raise ValueError('Unexpected continuation option changes')
    if binary_hash(folder/'restart_input.dat') != spec['source_sha256']['restart_flow.dat']:
        raise ValueError('Wrong initial checkpoint')
    if not all(row['Min CFL'] == 2 and row['Max CFL'] == 2 for row in rows):
        raise ValueError('Fixed CFL2 not maintained')
    restart = inspect_restart(folder/'restart_flow.dat', spec['mesh_points'])
    _, wall = read_surface(folder/'surface_flow.vtk'); ranges = restart['field_ranges']
    checks = {'positive_density': ranges['Density'][0] > 0,
              'positive_energy_density': ranges['Energy'][0] > 0,
              'nonnegative_tke': ranges['Turb_Kin_Energy'][0] >= 0,
              'positive_omega': ranges['Omega'][0] > 0,
              'positive_transition_reynolds': ranges['LM_Re_t'][0] > 0,
              'positive_wall_pressure': bool(np.all(wall['Pressure'] > 0)),
              'positive_wall_temperature': bool(np.all(wall['Temperature'] > 0))}
    preserved = {name: binary_hash(SOURCE/name) == value for name, value in spec['source_sha256'].items()}
    if not all(preserved.values()): raise ValueError('Protected source changed')
    report = {'updates': len(rows), 'lineage_completed_updates': 702,
              'config_differences': differences, 'history_screen': assess(rows),
              'diagnostics': diagnostics(rows), 'restart': restart, 'state_sign_checks': checks,
              'linear_target_misses': {k: sum(row[k] > -6 for row in rows)
                                       for k in ['LinSolRes', 'LinSolResTurb', 'LinSolResTrans']},
              'max_y_plus': float(wall['Y_Plus'].max()),
              'wall_changes_from_source': wall_comparison(SOURCE/'surface_flow.vtk', folder/'surface_flow.vtk'),
              'source_preserved': preserved, 'aerodynamic_validated': False,
              'actual_design_eligible': False, 'qualified_coefficients': None,
              'limits': 'Fixed-CFL numerical history only. Lineage count includes301 CFL1 plus401 CFL2 updates; no physical time, mesh independence, inflow match or measurement validation.'}
    (root/'analysis.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


def campaign(destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/run/mesh.su2\n')
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY: raise ValueError('Executable differs')
    previous = json.loads((SOURCE.parent/'analysis.json').read_text())
    batch = json.loads((SOURCE/'run.json').read_text())
    if batch['status'] != 'batch_completed' or batch['history_rows'] != 100:
        raise ValueError('Source trial incomplete')
    if binary_hash(SOURCE/'restart_flow.dat') != previous['finite_checkpoint']['sha256']:
        raise ValueError('Source checkpoint differs')
    packed = SOURCE/'mesh.su2.gz'; mesh = root/'mesh.su2'
    mesh.write_bytes(gzip.decompress(packed.read_bytes()))
    if binary_hash(mesh) != batch['input_sha256']['mesh.su2']: raise ValueError('Mesh differs')
    spec = {'source': str(SOURCE), 'source_sha256': {name: binary_hash(SOURCE/name) for name in PROTECTED},
            'mesh_sha256': binary_hash(mesh), 'mesh_points': 175775, 'executable_sha256': EXPECTED_BINARY,
            'source_completed_updates': 401, 'updates': 301, 'cfl': 2., 'threads': 1,
            'linear_cap': 20, 'timeout_seconds': 1200,
            'hypothesis': 'Continue conservative CFL2 candidate long enough to apply unchanged three100-window history policy; test stationarity without changing physics/numerics.',
            'acceptance': 'Existing aero.su2_convergence.assess, plus recorded finite/sign/linear diagnostics; never sufficient alone for physical qualification.',
            'failure': 'Retain nonfinite/solver-failed evidence and reject promotion. Do not relax gates or tune to experimental forces.'}
    (root/'experiment.json').write_text(json.dumps(spec, indent=2)+'\n')
    config = root/'input.cfg'; config.write_bytes((SOURCE/'case.cfg').read_bytes())
    print('Running301 updates at fixed CFL2 from protected checkpoint401', flush=True)
    start = time.perf_counter()
    result = run(EXECUTABLE, config, mesh, root/'run', iterations=301, timeout_s=1200, threads=1,
                 restart_source=SOURCE/'restart_flow.dat', iteration_offset=401, history_fields=HISTORY)
    (root/'timing.json').write_text(json.dumps({'process_wall_seconds_including_import_output': time.perf_counter()-start}, indent=2)+'\n')
    shutil.copyfile(packed, root/'run/mesh.su2.gz')
    if result['status'] != 'batch_completed': raise RuntimeError('Continuation failed; evidence retained')
    report = analyze(root)
    from aero.plot_su2_convergence import plot
    plot(root/'run')
    print(json.dumps({k: report[k] for k in ['history_screen', 'linear_target_misses', 'state_sign_checks']}, indent=2))


if __name__ == '__main__':
    import sys
    campaign(sys.argv[1])
