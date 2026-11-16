"""Bounded fresh convergence block on the separate measured E387 mesh."""
import gzip
import json
from pathlib import Path
import re
import shutil
import struct
import numpy as np
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_convergence import assess
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY
from aero.su2_surface_stabilization import wall_comparison
from aero.su2_wall_probe import read_surface

SOURCE = Path('output/e387_boundary_mesh/20261115')
FIELDS = ['x', 'y', 'Density', 'Momentum_x', 'Momentum_y', 'Energy',
          'Turb_Kin_Energy', 'Omega', 'LM_gamma', 'LM_Re_t']


def inspect_restart(path, expected_points):
    raw = Path(path).read_bytes()
    if len(raw) < 350:
        raise ValueError('Truncated restart header')
    magic, count, points, precision, _ = struct.unpack('<5i', raw[:20])
    if magic != 535532 or count != 10 or points != expected_points or precision not in (0, 8):
        raise ValueError('Unexpected pinned 2D SST-LM restart layout')
    names = [raw[20+33*i:20+33*(i+1)].split(b'\0')[0].decode() for i in range(count)]
    if names != FIELDS:
        raise ValueError('Unexpected restart field identities')
    offset = 20+33*count
    if len(raw) < offset+8*points*count:
        raise ValueError('Truncated restart fields')
    data = np.frombuffer(raw, dtype='<f8', count=points*count, offset=offset).reshape(points, count)
    if not np.all(np.isfinite(data)):
        raise ValueError('Nonfinite restart state')
    return {'point_count': points, 'field_names': names, 'all_field_values_finite': True,
            'field_ranges': {key: [float(data[:, i].min()), float(data[:, i].max())]
                             for i, key in enumerate(names)},
            'sha256': binary_hash(path),
            'scope': 'Pinned-format, finite-state checkpoint screen; no restart trajectory or physical qualification'}


def summarize(root):
    root = Path(root); folder = root/'run'
    spec = json.loads((root/'experiment.json').read_text())
    batch = json.loads((folder/'run.json').read_text())
    rows = read_history(folder/'history.csv')
    if batch['status'] != 'batch_completed' or len(rows) != spec['updates']:
        raise ValueError('Bounded block incomplete; preserve evidence without promotion')
    initial = read_history(SOURCE/'import_probe/history.csv')[0]
    matched = {key: rows[0][key]-initial[key] for key in ['CL', 'CD', 'CMz', 'rms[Rho]', 'rms[LM_1]', 'rms[LM_2]']}
    if any(value != 0 for value in matched.values()):
        raise ValueError('Fresh startup differs from the pinned import record')
    points, wall = read_surface(folder/'surface_flow.vtk')
    yplus = wall['Y_Plus']
    report = {'completed_updates': len(rows), 'fresh_startup_difference_from_import': matched,
              'history_screen': assess(rows),
              'wall': {'point_count': len(points), 'maximum_y_plus': float(yplus.max()),
                       'y_plus_quantiles': np.quantile(yplus, [0, .5, .95, 1]).tolist(),
                       'fraction_y_plus_above_one': float(np.mean(yplus > 1)),
                       'intermittency_range': [float(wall['LM_gamma'].min()), float(wall['LM_gamma'].max())],
                       'converged_wall_resolution_accepted': False},
              'startup_to_endpoint_wall_changes': wall_comparison(SOURCE/'import_probe/surface_flow.vtk', folder/'surface_flow.vtk'),
              'linear_target_misses': {key: sum(row[key] > -6 for row in rows)
                                       for key in ['LinSolRes', 'LinSolResTurb', 'LinSolResTrans']},
              'restart': inspect_restart(folder/'restart_flow.dat', spec['mesh_points']),
              'surface_sha256': binary_hash(folder/'surface_flow.vtk'),
              'source_case_preserved': binary_hash(SOURCE/'import_probe/case.cfg') == spec['import_case_sha256'],
              'source_wall_preserved': binary_hash(SOURCE/'import_probe/surface_flow.vtk') == spec['initial_wall_sha256'],
              'qualified_coefficients': None, 'aerodynamic_validated': False, 'actual_design_eligible': False,
              'scope': 'Fresh startup to bounded endpoint on one mesh; wall changes are not successive settled-window convergence or mesh/experimental validation'}
    (root/'assessment.json').write_text(json.dumps(report, indent=2)+'\n')
    return report


def campaign(destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY:
        raise ValueError('Pinned executable identity differs')
    selected = SOURCE/'pilot16'
    inspection = json.loads((selected/'inspection.json').read_text())
    if not inspection['development_targets_passed']:
        raise ValueError('Mesh development gate fails')
    manifest = json.loads((selected/'archive.json').read_text())
    packed = selected/'mesh.su2.gz'
    if binary_hash(packed) != manifest['compressed_sha256']:
        raise ValueError('Mesh archive identity differs')
    mesh = root/'mesh.su2'; mesh.write_bytes(gzip.decompress(packed.read_bytes()))
    if binary_hash(mesh) != manifest['mesh_sha256']:
        raise ValueError('Mesh identity differs')
    spec = {'updates': 301, 'start': 'fresh freestream; the one-update import had no restart output',
            'mesh_sha256': manifest['mesh_sha256'], 'mesh_points': inspection['nodes'],
            'executable_sha256': EXPECTED_BINARY, 'threads': 1, 'timeout_seconds': 1200,
            'import_case_sha256': binary_hash(SOURCE/'import_probe/case.cfg'),
            'initial_wall_sha256': binary_hash(SOURCE/'import_probe/surface_flow.vtk'),
            'fixed_cfl': 1., 'linear_cap': 20,
            'hypothesis': 'Characterize initial settling at unchanged nominal reference conditions and retain a restartable endpoint',
            'acceptance': 'Existing three nonoverlapping 100-update force/residual windows unchanged; checkpoint finite-state checks separate',
            'limits': 'One geometry/mesh/inflow assumption; no mesh/domain or physical validation'}
    (root/'experiment.json').write_text(json.dumps(spec, indent=2)+'\n')
    text, changes = re.subn(r'^OUTPUT_FILES\s*=.*$', 'OUTPUT_FILES= (RESTART, SURFACE_PARAVIEW_ASCII)',
                           (SOURCE/'import_probe/case.cfg').read_text(), flags=re.MULTILINE)
    if changes != 1:
        raise ValueError('Output option absent/duplicated')
    config = root/'input.cfg'; config.write_text(text)
    print('Running 301 fresh updates with unchanged physics, mesh and fixed CFL=1', flush=True)
    result = run(EXECUTABLE, config, mesh, root/'run', iterations=301, threads=1,
                 timeout_s=1200, history_fields=HISTORY)
    shutil.copyfile(packed, root/'run/mesh.su2.gz')
    (root/'.gitignore').write_text('/mesh.su2\n/run/mesh.su2\n')
    if result['status'] != 'batch_completed':
        raise RuntimeError('Block did not complete; inspect retained solver evidence')
    report = summarize(root)
    print(json.dumps({'updates': report['completed_updates'], 'screen_passed': report['history_screen']['steady_history_screen_passed'],
                      'max_y_plus': report['wall']['maximum_y_plus'], 'qualified_coefficients': None}, indent=2))


if __name__ == '__main__':
    import sys
    campaign(sys.argv[1])
