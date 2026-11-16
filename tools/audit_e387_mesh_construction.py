"""Archive primary-source provenance and replay discrete mesh measurements."""
import json
import urllib.request
from pathlib import Path
from aero.e387_mesh_geometry import measure_contour
from aero.su2_backend import binary_hash
from aero.su2_residual_hotspots import read_mesh

ROOT = Path('output/su2_mesh_construction/20261115')
SOURCE = Path('output/su2_linear_effort/20261115/surface_stabilization/interval')


def audit():
    ROOT.mkdir(parents=True, exist_ok=True)
    url = 'https://api.github.com/repos/su2code/Tutorials/git/trees/v8.6.0?recursive=1'
    tree = json.load(urllib.request.urlopen(url))
    if tree['truncated']:
        raise ValueError('Incomplete tree inventory')
    inventory = {'url': url, 'tree_sha': tree['sha'], 'truncated': False,
                 'e387_paths': [r['path'] for r in tree['tree'] if 'e387' in r['path'].lower()],
                 'scope': 'No mesh generator in these E387 paths; absence elsewhere is not established.'}
    (ROOT/'repository_inventory.json').write_text(json.dumps(inventory, indent=2)+'\n')
    sources = []
    for path, ranges in [('Common/src/geometry/CPhysicalGeometry.cpp', [(4331, 4340), (4374, 4388)]),
                         ('SU2_CFD/src/solvers/CEulerSolver.cpp', [(1471, 1478)])]:
        url = 'https://raw.githubusercontent.com/su2code/SU2/v8.6.0/'+path
        raw = urllib.request.urlopen(url).read()
        import hashlib
        lines = raw.decode().splitlines()
        sources.append({'url': url, 'sha256': hashlib.sha256(raw).hexdigest(),
                        'excerpts': [{'first_line': a, 'last_line': b, 'text': '\n'.join(lines[a-1:b])}
                                     for a, b in ranges]})
    (ROOT/'source_excerpts.json').write_text(json.dumps(sources, indent=2)+'\n')
    points, _, markers = read_mesh(SOURCE/'ogrid_e387.su2')
    result = measure_contour(points, markers['Airfoil'])
    result.update({'mesh_sha256': binary_hash(SOURCE/'ogrid_e387.su2'),
                   'configured_reynolds_length': 1., 'configured_reynolds': 200000.,
                   'configured_moment_length': 1., 'configured_moment_origin_xy': [.25, 0.],
                   'logged_force_reference_area': .994034,
                   'conditional_reynolds_on_sampled_chord': 200000*result['sampled_chord'],
                   'nominal_reynolds_length_equals_sampled_chord': False,
                   'benchmark_geometry_accepted': False, 'aerodynamic_validated': False})
    (ROOT/'measurements.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    audit()
