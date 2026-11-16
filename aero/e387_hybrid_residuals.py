"""One-update pointwise residual probe for the measured hybrid mesh."""
import gzip
import json
from pathlib import Path
import re
import shutil
import numpy as np
from scipy.spatial import cKDTree
from aero.e387_boundary_mesh import read_su2
from aero.su2_backend import binary_hash, read_history, run
from aero.su2_linear_effort import HISTORY
from aero.su2_reproducibility import EXECUTABLE, EXPECTED_BINARY
from aero.su2_residual_hotspots import quad_quality
from aero.su2_wall_probe import read_surface

SOURCE = Path('output/e387_cfl_comparison/20261115/matched100/cfl1')
RESIDUALS = [('Residual_Density', 'rms[Rho]'), ('Residual_LM_intermittency', 'rms[LM_1]'),
             ('Residual_LM_RE_THETA_T', 'rms[LM_2]')]


def turbulence_samples(points, fields):
    """Isotropic TKE-based intensity; no incident-tunnel matching implied."""
    velocity = fields['Momentum']/fields['Density'][:,None]
    if not np.allclose(velocity, fields['Velocity'], rtol=2e-6, atol=1e-8):
        raise ValueError('Exported velocity scaling inconsistent with conservative state')
    speed = np.linalg.norm(velocity, axis=1); k = fields['Turb_Kin_Energy']
    if np.any(k < 0):
        raise ValueError('Negative TKE')
    valid = speed > .0006
    tu = np.full(len(speed), np.nan); tu[valid] = 100*np.sqrt(2*k[valid]/3)/speed[valid]
    x,y = points[:,0],points[:,1]
    regions = {'far_upstream_window': (x < -20)&(abs(y)<5),
               'approach_window': (x>-.5)&(x<-.2)&(abs(y)<.05)}
    result = {}
    for name, mask in regions.items():
        mask = mask&valid; values = tu[mask]
        result[name] = {'points': len(values), 'tu_percent_quantiles': np.quantile(values,[0,.5,1]).tolist() if len(values) else None}
    return {'formula': 'Tu_percent=100*sqrt(2*k/3)/norm(Momentum/Density)',
            'regions': result,
            'limits': 'Unconverged state, isotropic TKE diagnostic. Rectangular windows, velocity cutoff0.0006; no freestream-decay or tunnel-disturbance qualification.'}


def node_metrics(points, cells):
    """Min incident winding-normalized corner quality and max edge ratio."""
    minimum = np.full(len(points), np.inf); maximum = np.zeros(len(points)); global_min = 1.
    counts = {}
    for size in [3,4]:
        ids = np.array([cell for cell in cells if len(cell) == size], int)
        counts[str(size)] = len(ids)
        if not len(ids):
            continue
        quality, ratio = quad_quality(points, ids)  # Same corner formula for linear tri/quad polygons.
        if np.any(quality <= 0):
            raise ValueError('Nonpositive winding-normalized corner')
        np.minimum.at(minimum, ids.ravel(), np.repeat(quality, size))
        np.maximum.at(maximum, ids.ravel(), np.repeat(ratio, size))
        global_min = min(global_min, float(quality.min()))
    if not np.all(np.isfinite(minimum)):
        raise ValueError('Unused mesh nodes')
    return minimum, maximum, global_min, counts


def residual_summary(values, history_log_rms, masks):
    values = np.asarray(values)
    energy = values**2; total = float(energy.sum())
    if values.ndim != 1 or not np.all(np.isfinite(values)) or not np.isfinite(total) or total <= 0:
        raise ValueError('Invalid residual field')
    log_rms = float(np.log10(np.sqrt(np.mean(energy))))
    if abs(log_rms-history_log_rms) > 1e-6:
        raise ValueError('Exported residual/history RMS normalization mismatch')
    order = np.argsort(energy)[::-1]
    return {'export_log10_rms': log_rms, 'history_log10_rms': history_log_rms,
            'export_minus_history_log10_rms': log_rms-history_log_rms,
            'maximum_absolute': float(np.max(np.abs(values))),
            'top_one_percent_squared_residual_share': float(energy[order[:max(1,int(.01*len(values)))]].sum()/total),
            'regions': {name: {'points': int(np.count_nonzero(mask)),
                               'squared_residual_share': float(energy[mask].sum()/total)} for name,mask in masks.items()}}


def analyze(root):
    root = Path(root); probe = root/'probe'; manifest = json.loads((root/'exports.json').read_text())
    packed = probe/'flow.vtk.gz'
    if binary_hash(packed) != manifest['compressed_volume_sha256']:
        raise ValueError('Compressed volume differs')
    volume = probe/'flow.vtk'
    if not volume.exists():
        volume.write_bytes(gzip.decompress(packed.read_bytes()))
    if binary_hash(volume) != manifest['volume_sha256']:
        raise ValueError('Volume identity differs')
    points, fields = read_surface(volume)
    if not np.all(np.isfinite(points)) or np.max(abs(points[:,2])) > 1e-12:
        raise ValueError('Expected finite planar points')
    mesh_points, cells, markers = read_su2(probe/'mesh.su2')
    distance, mapping = cKDTree(mesh_points).query(points[:,:2])
    if len(points) != len(mesh_points) or np.max(distance) > 1e-5 or len(np.unique(mapping)) != len(mapping):
        raise ValueError('Volume and mesh node identities do not match')
    quality, aspect, global_min, counts = node_metrics(mesh_points, cells)
    wall_distance = cKDTree(mesh_points[np.unique(markers['Airfoil'])]).query(points[:,:2])[0]
    x,y = points[:,0],points[:,1]
    masks = {'near_airfoil_box': (x>-.2)&(x<1.2)&(abs(y)<.25),
             'wall_node_distance_lt0p01': wall_distance<.01,
             'leading_edge_box': (abs(x)<.05)&(abs(y)<.05),
             'trailing_edge_box': (x>.95)&(x<1.05)&(abs(y)<.05),
             'downstream_x_gt1p2': x>1.2,
             'upstream_x_lt_m0p2': x<-.2}
    rows = read_history(probe/'history.csv')
    if len(rows) != 1:
        raise ValueError('Expected one diagnostic update')
    result = {'points': len(points), 'cell_counts_by_vertex_count': counts,
              'global_min_corner_quality': global_min, 'maximum_node_map_distance': float(distance.max()),
              'region_definitions': {'near_airfoil_box':'-.2<x<1.2, abs(y)<.25',
                    'wall_node_distance_lt0p01':'distance to nearest wall NODE <.01; not a physical boundary-layer definition',
                    'leading_edge_box':'abs(x)<.05, abs(y)<.05', 'trailing_edge_box':'.95<x<1.05, abs(y)<.05',
                    'downstream_x_gt1p2':'x>1.2', 'upstream_x_lt_m0p2':'x<-.2'},
              'region_norms':'Unweighted sum(residual^2) share; regions overlap and are not integrated physical errors',
              'turbulence_diagnostics': turbulence_samples(points, fields),
              'residuals': {}, 'aerodynamic_validated': False, 'actual_design_eligible': False,
              'scope':'One diagnostic update from lineage401 to402. Localization is not a root-cause, physical or mesh-independence proof.'}
    for key, history_key in RESIDUALS:
        values = fields[key]; summary = residual_summary(values, rows[0][history_key], masks)
        top = np.argsort(np.abs(values))[-10:][::-1]
        summary['top_points'] = [{'xy': points[i,:2].tolist(), 'mesh_node': int(mapping[i]),
            'residual': float(values[i]), 'wall_node_distance': float(wall_distance[i]),
            'incident_min_corner_quality': float(quality[mapping[i]]),
            'incident_max_edge_ratio': float(aspect[mapping[i]])} for i in top]
        result['residuals'][key] = summary
    (root/'localization.json').write_text(json.dumps(result, indent=2)+'\n')
    return result


def campaign(destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    (root/'.gitignore').write_text('/mesh.su2\n/probe/mesh.su2\n/probe/flow.vtk\n')
    if binary_hash(EXECUTABLE) != EXPECTED_BINARY:
        raise ValueError('Executable differs')
    source_spec = json.loads((SOURCE.parent/'experiment.json').read_text())
    source_run = json.loads((SOURCE/'run.json').read_text())
    if source_run['status'] != 'batch_completed' or source_run['history_rows'] != 100:
        raise ValueError('Source fork incomplete')
    checkpoint = SOURCE/'restart_flow.dat'; digest = binary_hash(checkpoint)
    mesh = root/'mesh.su2'; mesh.write_bytes(gzip.decompress((SOURCE/'mesh.su2.gz').read_bytes()))
    if binary_hash(mesh) != source_spec['mesh_sha256']:
        raise ValueError('Mesh differs')
    spec = {'source': str(SOURCE), 'source_update_count': 401, 'probe_extra_updates': 1,
            'checkpoint_sha256': digest, 'mesh_sha256': source_spec['mesh_sha256'],
            'source_case_sha256': binary_hash(SOURCE/'case.cfg'), 'executable_sha256': EXPECTED_BINARY,
            'purpose':'Localize density/transition algebraic residuals on the new hybrid mesh without changing physics/numerics'}
    (root/'experiment.json').write_text(json.dumps(spec, indent=2)+'\n')
    text = (SOURCE/'case.cfg').read_text()
    for key,value in [('OUTPUT_FILES','(PARAVIEW_ASCII, SURFACE_PARAVIEW_ASCII)'),
                      ('VOLUME_OUTPUT','(COORDINATES, SOLUTION, PRIMITIVE, RESIDUAL)')]:
        text,count = re.subn(rf'^{key}\s*=.*$', f'{key}= {value}', text, flags=re.MULTILINE)
        if count != 1:
            raise ValueError('Absent/duplicated output setting')
    config = root/'input.cfg'; config.write_text(text)
    result = run(EXECUTABLE, config, mesh, root/'probe', iterations=1, threads=1,
                 timeout_s=180, restart_source=checkpoint, iteration_offset=401, history_fields=HISTORY)
    shutil.copyfile(SOURCE/'mesh.su2.gz', root/'probe/mesh.su2.gz')
    if result['status'] != 'batch_completed' or result['history_rows'] != 1:
        raise RuntimeError('Diagnostic export failed')
    volume = root/'probe/flow.vtk'; packed = root/'probe/flow.vtk.gz'
    packed.write_bytes(gzip.compress(volume.read_bytes(), mtime=0))
    exports = {'volume_sha256': binary_hash(volume), 'compressed_volume_sha256': binary_hash(packed),
               'surface_sha256': binary_hash(root/'probe/surface_flow.vtk'),
               'source_checkpoint_preserved': binary_hash(checkpoint) == digest,
               'source_case_preserved': binary_hash(SOURCE/'case.cfg') == spec['source_case_sha256']}
    (root/'exports.json').write_text(json.dumps(exports, indent=2)+'\n')
    if not exports['source_checkpoint_preserved'] or not exports['source_case_preserved']:
        raise ValueError('Source evidence changed')
    report = analyze(root)
    print(json.dumps({key: {'maximum': value['top_points'][0], 'regions': value['regions']}
                      for key,value in report['residuals'].items()}, indent=2))


if __name__ == '__main__':
    import sys
    campaign(sys.argv[1])
