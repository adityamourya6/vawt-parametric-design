"""Matched-state implicit low-Mach preconditioner diagnostic, not polar release."""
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

SOURCE = Path('output/e387_acceleration_continuation/20261116/block01/run')
AUDIT = Path('output/e387_lowmach_audit/20261116/audit.json')
CASES = [('off', 'NO'), ('on', 'YES')]
PROTECTED = ['case.cfg', 'history.csv', 'restart_flow.dat', 'surface_flow.vtk', 'run.json']


def compare(root):
    root = Path(root); spec = json.loads((root/'experiment.json').read_text()); cases = {}
    for label, setting in CASES:
        folder = root/label; batch = json.loads((folder/'run.json').read_text())
        if binary_hash(folder/'restart_input.dat') != spec['source_sha256']['restart_flow.dat']:
            raise ValueError('Branch initial state differs')
        case = {'batch_status': batch['status'], 'qualified_coefficients': None}
        if batch['status'] == 'batch_completed':
            rows = read_history(folder/'history.csv')
            if len(rows) != 100 or not all(r['Min CFL'] == 2 and r['Max CFL'] == 2 for r in rows):
                raise ValueError('Wrong iteration count or CFL')
            checkpoint = inspect_restart(folder/'restart_flow.dat', spec['mesh_points'])
            _, wall = read_surface(folder/'surface_flow.vtk'); bounds = checkpoint['field_ranges']
            case.update({'diagnostics': diagnostics(rows), 'history_screen': assess(rows), 'restart': checkpoint,
                         'linear_target_misses': {key: sum(r[key] > -6 for r in rows) for key in ['LinSolRes', 'LinSolResTurb', 'LinSolResTrans']},
                         'state_sign_checks': {'positive_density': bounds['Density'][0] > 0, 'positive_energy_density': bounds['Energy'][0] > 0,
                                               'nonnegative_tke': bounds['Turb_Kin_Energy'][0] >= 0, 'positive_omega': bounds['Omega'][0] > 0,
                                               'positive_transition_reynolds': bounds['LM_Re_t'][0] > 0,
                                               'positive_wall_pressure': bool(np.all(wall['Pressure'] > 0)), 'positive_wall_temperature': bool(np.all(wall['Temperature'] > 0))},
                         'max_y_plus': float(wall['Y_Plus'].max()),
                         'wall_changes_from_source': wall_comparison(SOURCE/'surface_flow.vtk', folder/'surface_flow.vtk')})
        cases[label] = case
    a, b = options(root/'off/case.cfg'), options(root/'on/case.cfg')
    differences = {k: {'off': a.get(k), 'on': b.get(k)} for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
    if differences != {'LOW_MACH_PREC': {'off': 'NO', 'on': 'YES'}}:
        raise ValueError('Coupled settings changed')
    preserved = {name: binary_hash(SOURCE/name) == sha for name,sha in spec['source_sha256'].items()}
    if not all(preserved.values()): raise ValueError('Protected source changed')
    report = {'cases': cases, 'paired_config_differences': differences, 'source_preserved': preserved,
              'audit_preserved': binary_hash(AUDIT) == spec['audit_sha256'],
              'candidate_promoted': False, 'aerodynamic_validated': False, 'actual_design_eligible': False,
              'qualified_coefficients': None,
              'limits': '100-update numerical conditioning test, not physical time or proof of cause. No branch can qualify the original three100-window screen. Inner/sign/finite checks are limited diagnostics.'}
    (root/'comparison.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


def campaign(destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/off/mesh.su2\n/on/mesh.su2\n')
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY: raise ValueError('Executable differs')
    audit = json.loads(AUDIT.read_text()); previous = json.loads((SOURCE.parent/'analysis.json').read_text())
    if binary_hash(SOURCE/'case.cfg') != audit['case_sha256'] or binary_hash(SOURCE/'restart_flow.dat') != audit['checkpoint_sha256']:
        raise ValueError('Audited source changed')
    if binary_hash(SOURCE/'restart_flow.dat') != previous['restart']['sha256']: raise ValueError('Checkpoint differs')
    batch = json.loads((SOURCE/'run.json').read_text()); packed = SOURCE/'mesh.su2.gz'
    mesh = root/'mesh.su2'; mesh.write_bytes(gzip.decompress(packed.read_bytes()))
    if binary_hash(mesh) != batch['input_sha256']['mesh.su2']: raise ValueError('Mesh differs')
    spec = {'source': str(SOURCE), 'source_sha256': {name: binary_hash(SOURCE/name) for name in PROTECTED},
            'audit_sha256': binary_hash(AUDIT), 'executable_sha256': EXPECTED_BINARY, 'mesh_sha256': binary_hash(mesh),
            'mesh_points': 175775, 'source_completed_updates': 702, 'updates_each': 100, 'cfl': 2., 'threads': 1,
            'linear_cap': 20, 'timeout_seconds_each': 600, 'hypothesis': audit['hypothesis'],
            'decision_policy': audit['trial']['policy'],
            'stop_rule': 'Bounded100 updates each or backend failure/timeout; retain failures. No acceptance thresholds relaxed and no calibration to measurements.'}
    (root/'experiment.json').write_text(json.dumps(spec, indent=2)+'\n')
    for label, setting in CASES:
        config = root/(label+'_input.cfg')
        config.write_text((SOURCE/'case.cfg').read_text()+'\nLOW_MACH_PREC= '+setting+'\n')
        print('Running matched100-update LOW_MACH_PREC='+setting, flush=True)
        start = time.perf_counter()
        result = run(EXECUTABLE, config, mesh, root/label, iterations=100, timeout_s=600, threads=1,
                     restart_source=SOURCE/'restart_flow.dat', iteration_offset=702, history_fields=HISTORY)
        (root/label/'timing.json').write_text(json.dumps({'process_wall_seconds_including_import_output': time.perf_counter()-start}, indent=2)+'\n')
        shutil.copyfile(packed, root/label/'mesh.su2.gz')
        print(label+': '+result['status'], flush=True)
        if result['status'] == 'batch_completed':
            from aero.plot_su2_convergence import plot
            plot(root/label)
    report = compare(root)
    print(json.dumps({label: {k:v for k,v in case.items() if k in ['batch_status','diagnostics','linear_target_misses','state_sign_checks']} for label,case in report['cases'].items()}, indent=2))


if __name__ == '__main__':
    import sys
    campaign(sys.argv[1])
