"""Matched-start CFL diagnostic; short forks cannot qualify steady polars."""
import gzip
import json
from pathlib import Path
import re
import shutil
import time
import numpy as np
from aero.e387_measured_convergence import inspect_restart
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_convergence import assess
from aero.su2_continuation_report import options
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison
from aero.su2_wall_probe import read_surface

SOURCE = Path('output/e387_measured_convergence/20261115/block01')
CASES = [('cfl1', 1.), ('cfl0p25', .25)]


def diagnostics(rows, window=10):
    if type(window) is not int or window < 2:
        raise ValueError('Diagnostic window must be integer >=2')
    if len(rows) < 2*window:
        raise ValueError('Insufficient diagnostic windows')
    keys = ['Inner_Iter', 'CL', 'CD', 'CMz', 'rms[Rho]', 'rms[LM_1]', 'rms[LM_2]']
    values = np.array([[r[k] for k in keys] for r in rows])
    if not np.all(np.isfinite(values)) or not np.all(np.diff(values[:, 0]) == 1):
        raise ValueError('Expected finite consecutive history')
    result = {}
    for key in keys[1:]:
        x = np.array([r[key] for r in rows]); first = float(x[:window].mean()); last = float(x[-window:].mean())
        result[key] = {'first_window_mean': first, 'last_window_mean': last,
                       'last_minus_first_mean': last-first, 'minimum': float(x.min()), 'maximum': float(x.max())}
    return {'updates': len(rows), 'diagnostic_window': window, 'fields': result,
            'scope': 'Finite-interval changes; these ten-update diagnostics do not replace the existing convergence screen'}


def compare(root):
    root = Path(root); spec = json.loads((root/'experiment.json').read_text())
    results = {}; histories = {}
    for label, cfl in CASES:
        folder = root/label; batch = json.loads((folder/'run.json').read_text())
        rows = read_history(folder/'history.csv')
        if batch['status'] != 'batch_completed' or len(rows) != spec['updates_each']:
            raise ValueError('Incomplete matched fork; no comparison promotion')
        if binary_hash(folder/'restart_input.dat') != spec['source_restart_sha256']:
            raise ValueError('Fork initial state differs')
        points, fields = read_surface(folder/'surface_flow.vtk')
        results[label] = {'cfl': cfl, 'diagnostics': diagnostics(rows), 'branch_history_screen': assess(rows),
                          'linear_target_misses': {key: sum(row[key] > -6 for row in rows)
                                                   for key in ['LinSolRes', 'LinSolResTurb', 'LinSolResTrans']},
                          'wall_point_count': len(points), 'max_y_plus': float(fields['Y_Plus'].max()),
                          'wall_changes_from_source': wall_comparison(SOURCE/'run/surface_flow.vtk', folder/'surface_flow.vtk'),
                          'restart': inspect_restart(folder/'restart_flow.dat', spec['mesh_points']),
                          'surface_sha256': binary_hash(folder/'surface_flow.vtk')}
        histories[label] = rows
    left, right = options(root/'cfl1/case.cfg'), options(root/'cfl0p25/case.cfg')
    differences = {key: {'left': left.get(key), 'right': right.get(key)}
                   for key in left.keys() | right.keys() if left.get(key) != right.get(key)}
    if set(differences) != {'CFL_NUMBER'}:
        raise ValueError('Unexpected coupled configuration changes')
    probe = read_history(SOURCE/'restart_probe/history.csv')[0]
    replay = {key: histories['cfl1'][0][key]-probe[key]
              for key in ['CL', 'CD', 'CMz', 'rms[Rho]', 'rms[LM_1]', 'rms[LM_2]']}
    if any(value != 0 for value in replay.values()):
        raise ValueError('Control restart startup differs from saved load probe')
    # Equal nominal sum(CFL) is an auxiliary progress comparison, not equal
    # physical time or an exact match of spatially varying local time steps.
    budget = {'nominal_sum_cfl': 25., 'control_updates': 25, 'lower_cfl_updates': 100,
              'control_diagnostics': diagnostics(histories['cfl1'][:25]),
              'lower_cfl_diagnostics': diagnostics(histories['cfl0p25']),
              'endpoint_fields': {key: {'control': histories['cfl1'][24][key],
                                       'lower_cfl': histories['cfl0p25'][99][key],
                                       'lower_minus_control': histories['cfl0p25'][99][key]-histories['cfl1'][24][key]}
                                  for key in ['CL', 'CD', 'CMz', 'rms[Rho]', 'rms[LM_1]', 'rms[LM_2]']},
              'limits': 'Nominal pseudo-step budget only; different nonlinear states/local steps. No matched physical-time or endpoint-field claim.'}
    report = {'cases': results, 'paired_config_differences': differences,
              'initial_local_step_lower_over_control': {key: histories['cfl0p25'][0][key]/histories['cfl1'][0][key]
                                                        for key in ['Min DT', 'Max DT']},
              'control_first_history_difference_from_saved_restart_probe': replay,
              'nominal_budget_comparison': budget,
              'source_endpoint_preserved': binary_hash(SOURCE/'run/restart_flow.dat') == spec['source_restart_sha256'],
              'source_case_preserved': binary_hash(SOURCE/'run/case.cfg') == spec['source_case_sha256'],
              'source_wall_preserved': binary_hash(SOURCE/'run/surface_flow.vtk') == spec['source_wall_sha256'],
              'qualified_coefficients': None, 'aerodynamic_validated': False, 'actual_design_eligible': False,
              'scope': '100-update sensitivity forks; lower CFL may merely slow evolution. No relaxed convergence gate or physical repair claim.'}
    (root/'comparison.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


def campaign(destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/cfl1/mesh.su2\n/cfl0p25/mesh.su2\n')
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY:
        raise ValueError('Pinned executable differs')
    assessment = json.loads((SOURCE/'assessment.json').read_text())
    checkpoint = SOURCE/'run/restart_flow.dat'
    if binary_hash(checkpoint) != assessment['restart']['sha256']:
        raise ValueError('Source endpoint differs')
    source_spec = json.loads((SOURCE/'experiment.json').read_text())
    mesh = root/'mesh.su2'; packed = SOURCE/'run/mesh.su2.gz'
    mesh.write_bytes(gzip.decompress(packed.read_bytes()))
    if binary_hash(mesh) != source_spec['mesh_sha256']:
        raise ValueError('Mesh differs')
    spec = {'source': str(SOURCE), 'source_completed_updates': 301, 'updates_each': 100,
            'source_restart_sha256': binary_hash(checkpoint), 'source_case_sha256': binary_hash(SOURCE/'run/case.cfg'),
            'source_wall_sha256': binary_hash(SOURCE/'run/surface_flow.vtk'),
            'mesh_sha256': source_spec['mesh_sha256'], 'mesh_points': source_spec['mesh_points'],
            'executable_sha256': EXPECTED_BINARY, 'threads_each': 1, 'linear_cap': 20,
            'cases': dict(CASES), 'execution_order': [label for label, _ in CASES],
            'hypothesis': 'Reducing the fixed pseudo-time CFL may change late outer-residual growth despite converged inner solves',
            'diagnostics': 'Full histories, first/last ten-update means, ranges, inner targets, wall changes and checkpoint states',
            'auxiliary_progress_comparison': 'Control first25 versus lower-CFL100: same nominal sum(CFL)=25; not physical time',
            'acceptance': 'Existing three100-window force/residual policy unchanged. Each short fork alone is too short for qualification.',
            'limits': 'No numerical setting selected solely from slower change, and no physical benchmark/polar promotion'}
    (root/'experiment.json').write_text(json.dumps(spec, indent=2)+'\n')
    for label, cfl in CASES:
        text, count = re.subn(r'^CFL_NUMBER\s*=.*$', f'CFL_NUMBER= {cfl}',
                             (SOURCE/'run/case.cfg').read_text(), flags=re.MULTILINE)
        if count != 1:
            raise ValueError('CFL option absent or duplicated')
        config = root/f'{label}_input.cfg'; config.write_text(text)
        print(f'Running {label}: 100 updates from the same 301-update endpoint', flush=True)
        start = time.perf_counter()
        result = run(EXECUTABLE, config, mesh, root/label, iterations=100, threads=1,
                     timeout_s=600, restart_source=checkpoint, iteration_offset=301, history_fields=HISTORY)
        elapsed = time.perf_counter()-start
        (root/label/'timing.json').write_text(json.dumps({'process_wall_seconds_including_import_and_output': elapsed}, indent=2)+'\n')
        shutil.copyfile(packed, root/label/'mesh.su2.gz')
        if result['status'] != 'batch_completed' or result['history_rows'] != 100:
            raise RuntimeError('Matched fork incomplete; preserve failure evidence')
        if binary_hash(checkpoint) != spec['source_restart_sha256']:
            raise ValueError('Source checkpoint modified')
    report = compare(root)
    print(json.dumps({label: data['diagnostics']['fields']['rms[LM_2]'] for label,data in report['cases'].items()}, indent=2))


if __name__ == '__main__':
    import sys
    campaign(sys.argv[1])
