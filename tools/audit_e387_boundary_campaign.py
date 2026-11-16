"""Replay every pilot, preserving failures and lossless compressed mesh evidence."""
import gzip
import hashlib
import json
from pathlib import Path
from aero.e387_boundary_mesh import inspect_mesh, geometry_comparison
from aero.su2_backend import binary_hash

ROOT = Path('output/e387_boundary_mesh/20261115')


def audit(names=None):
    results = json.loads((ROOT/'campaign.json').read_text()) if names and (ROOT/'campaign.json').exists() else {}
    folders = [ROOT/name for name in names] if names else sorted(ROOT.glob('pilot*'))
    for folder in folders:
        print('Checking '+folder.name, flush=True)
        spec = json.loads((folder/'spec.json').read_text())
        path = folder/'mesh.su2'
        if path.exists():
            raw = path.read_bytes(); packed = gzip.compress(raw, mtime=0)
            (folder/'mesh.su2.gz').write_bytes(packed)
            manifest = {'mesh_sha256': hashlib.sha256(raw).hexdigest(),
                        'compressed_sha256': hashlib.sha256(packed).hexdigest()}
            (folder/'archive.json').write_text(json.dumps(manifest, indent=2)+'\n')
            try:
                result = inspect_mesh(path)
                result['wall_geometry'] = geometry_comparison(path, refined=spec.get('reference_sampling', 801) > 801)
            except ValueError as error:
                result = {'geometry_mesh_screen_passed': False, 'reason': str(error),
                          'cfd_mesh_accepted': False, 'aerodynamic_validated': False}
        else:
            result = {'geometry_mesh_screen_passed': False,
                      'reason': json.loads((folder/'mesh_report.json').read_text())['reason'],
                      'cfd_mesh_accepted': False, 'aerodynamic_validated': False}
        result['development_targets'] = {'minimum_corner_quality': .1,
                'max_reference_vertex_to_wall_distance': 1e-5,
                'max_first_wall_cell_height': 1.05e-5,
                'scope': 'Pilot development targets, not universal aerodynamic acceptance criteria'}
        result['development_targets_passed'] = bool(result['geometry_mesh_screen_passed'] and
                result['minimum_scaled_corner_jacobian'] >= .1 and
                max(result['wall_geometry']['reference_vertices_and_midpoints_to_wall_max'],
                    result['wall_geometry']['wall_vertices_and_midpoints_to_reference_max']) <= 1e-5 and
                result['wall_normal_cell_height_quantiles'][-1] <= 1.05e-5)
        (folder/'inspection.json').write_text(json.dumps(result, indent=2)+'\n')
        results[folder.name] = result
    (ROOT/'campaign.json').write_text(json.dumps(results, indent=2)+'\n')
    print(json.dumps({name: {'positive_topology': r['geometry_mesh_screen_passed'],
                            'development_targets_passed': r['development_targets_passed'],
                            'minimum_corner_quality': r.get('minimum_scaled_corner_jacobian'),
                            'reason': r.get('reason')} for name,r in results.items()}, indent=2))
    return results


if __name__ == '__main__':
    import sys
    audit(sys.argv[1:] or None)
