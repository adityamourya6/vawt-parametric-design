"""Separate NASA-contour boundary-layer mesh pilot; no CFD qualification."""
import json
from pathlib import Path
import sys
import numpy as np
from aero.su2_backend import binary_hash

CONTOURS = Path('output/e387_reference_contours/20261115')
PACKAGE = Path.home()/'AppData/Local/vawt-tools/gmsh-4.15.2'


def resample_wall(closed, spacing_scale=1.):
    """Space a polygonal approximation smoothly; retain LE and both TE ends."""
    body = np.asarray(closed, float)[:-1]
    le = int(np.argmin(body[:, 0])); parts = []
    for branch in [body[:le+1], body[le:]]:
        arc = np.r_[0., np.cumsum(np.linalg.norm(np.diff(branch, axis=0), axis=1))]
        s = np.linspace(0, arc[-1], 10001)
        xy = np.column_stack([np.interp(s, arc, branch[:, j]) for j in range(2)])
        size = spacing_scale*(.00025+.003*np.sqrt(np.maximum(np.sin(np.pi*np.clip(xy[:, 0], 0, 1)), 0)))
        monitor = np.r_[0., np.cumsum(np.diff(s)*.5*(1/size[:-1]+1/size[1:]))]
        targets = np.linspace(0, monitor[-1], int(np.ceil(monitor[-1]))+1)
        chosen = np.interp(targets, monitor, s)
        part = np.column_stack([np.interp(chosen, arc, branch[:, j]) for j in range(2)])
        part[[0, -1]] = branch[[0, -1]]
        parts.append(part)
    return np.vstack([parts[0], parts[1][1:]])


def polygon_distance(points, wall):
    """Distance to closed line segments, independent of mesher numbering."""
    a = np.asarray(wall); delta = np.roll(a, -1, axis=0)-a
    squared = np.sum(delta*delta, axis=1)
    if np.any(squared <= 0):
        raise ValueError('Degenerate wall segment')
    result = []
    for point in points:
        t = np.clip(np.sum((point-a)*delta, axis=1)/squared, 0, 1)
        result.append(float(np.min(np.linalg.norm(point-a-t[:, None]*delta, axis=1))))
    return np.array(result)


def read_su2(path):
    lines = [s.strip() for s in Path(path).read_text().splitlines() if s.strip() and not s.startswith('%')]
    def locate(key):
        return next(i for i, s in enumerate(lines) if s.split('=')[0].strip() == key)
    if int(lines[locate('NDIME')].split('=')[1]) != 2:
        raise ValueError('Expected 2D mesh')
    i = locate('NELEM'); count = int(lines[i].split('=')[1]); cells = []
    for line in lines[i+1:i+1+count]:
        row = list(map(int, line.split())); size = {5: 3, 9: 4}.get(row[0])
        if size is None:
            raise ValueError('Expected linear triangles/quads')
        cells.append(row[1:1+size])
    i = locate('NPOIN'); count = int(lines[i].split('=')[1]); points = np.full((count, 2), np.nan)
    for line in lines[i+1:i+1+count]:
        x, y, node = line.split(); node = int(node)
        if not 0 <= node < count or np.all(np.isfinite(points[node])):
            raise ValueError('Invalid/duplicate node ID')
        points[node] = [float(x), float(y)]
    if not np.all(np.isfinite(points)):
        raise ValueError('Missing or nonfinite node')
    markers = {}
    for i, line in enumerate(lines):
        if line.startswith('MARKER_TAG'):
            name = line.split('=')[1].strip(); n = int(lines[i+1].split('=')[1]); edges = []
            for s in lines[i+2:i+2+n]:
                row = list(map(int, s.split()))
                if row[0] != 3:
                    raise ValueError('Expected linear boundary edges')
                edges.append(row[1:3])
            if name in markers:
                raise ValueError('Duplicate marker')
            markers[name] = np.array(edges, int)
    return points, cells, markers


def inspect_mesh(path):
    points, cells, markers = read_su2(path)
    if set(markers) != {'Airfoil', 'Farfield'}:
        raise ValueError('Unexpected boundary identities')
    adjacency = {}; areas = []; corner_quality = []; counts = {3: 0, 4: 0}
    for index, cell in enumerate(cells):
        ids = np.array(cell)
        if np.any(ids < 0) or np.any(ids >= len(points)) or len(np.unique(ids)) != len(ids):
            raise ValueError('Invalid cell connectivity')
        q = points[ids]
        area = .5*np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1])
        areas.append(area); counts[len(cell)] += 1
        f = np.roll(q, -1, axis=0)-q; b = np.roll(q, 1, axis=0)-q
        cross = f[:, 0]*b[:, 1]-f[:, 1]*b[:, 0]
        corner_quality.append(float(np.min(cross/(np.linalg.norm(f, axis=1)*np.linalg.norm(b, axis=1)))))
        for a, b in zip(cell, np.roll(cell, -1)):
            key = tuple(sorted((int(a), int(b)))); adjacency.setdefault(key, []).append(index)
    if min(areas) <= 0 or min(corner_quality) <= 0:
        raise ValueError('Nonpositive area or corner Jacobian')
    if any(len(v) not in [1, 2] for v in adjacency.values()):
        raise ValueError('Nonmanifold mesh edge')
    marked = []
    for edges in markers.values():
        if len(edges) < 3 or np.any(edges < 0) or np.any(edges >= len(points)):
            raise ValueError('Invalid boundary connectivity')
        ids, degree = np.unique(edges, return_counts=True)
        if np.any(degree != 2):
            raise ValueError('Boundary is not closed')
        marked.extend(tuple(sorted(map(int, edge))) for edge in edges)
    boundary = {k for k, v in adjacency.items() if len(v) == 1}
    if len(set(marked)) != len(marked) or set(marked) != boundary:
        raise ValueError('Boundary coverage mismatch')
    used = np.unique(np.concatenate(cells))
    if len(used) != len(points) or len(points)-len(adjacency)+len(cells) != 0:
        raise ValueError('Unused nodes or unexpected annular topology')
    boundary_areas = {}
    for name, edges in markers.items():
        a, b = points[edges[:, 0]], points[edges[:, 1]]
        boundary_areas[name] = abs(.5*np.sum(a[:, 0]*b[:, 1]-b[:, 0]*a[:, 1]))
    expected_area = boundary_areas['Farfield']-boundary_areas['Airfoil']
    if expected_area <= 0 or abs(sum(areas)/expected_area-1) > 1e-9:
        raise ValueError('Fluid area differs from declared annular boundaries')
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    edges = np.array(list(adjacency))
    graph = coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(len(points), len(points)))
    if connected_components(graph, directed=False, return_labels=False) != 1:
        raise ValueError('Disconnected fluid mesh')
    heights = []; wall_quads = 0
    for a, b in markers['Airfoil']:
        cell = cells[adjacency[tuple(sorted((int(a), int(b))))][0]]
        wall_quads += len(cell) == 4
        vector = points[b]-points[a]; length = np.linalg.norm(vector)
        opposite = points[[i for i in cell if i not in (a, b)]]-points[a]
        height = np.abs(opposite[:, 0]*vector[1]-opposite[:, 1]*vector[0])/length
        heights.append(float(height.min()))
    return {'nodes': len(points), 'cells': len(cells), 'triangles': counts[3], 'quads': counts[4],
            'boundary_segments': {k: len(v) for k, v in markers.items()},
            'minimum_signed_cell_area': float(min(areas)), 'minimum_scaled_corner_jacobian': min(corner_quality),
            'total_cell_area': float(sum(areas)), 'boundary_defined_fluid_area': float(expected_area),
            'cells_below_corner_quality_0p1': int(np.count_nonzero(np.array(corner_quality) < .1)),
            'corner_quality_quantiles': np.quantile(corner_quality, [0, .01, .5, 1]).tolist(),
            'fluid_connected_components': 1, 'annulus_euler_characteristic': 0,
            'wall_adjacent_quads': int(wall_quads),
            'wall_normal_cell_height_quantiles': np.quantile(heights, [0, .5, .95, 1]).tolist(),
            'geometry_mesh_screen_passed': True, 'cfd_mesh_accepted': False, 'aerodynamic_validated': False}


def campaign(destination, resample=False, spacing_scale=1., relocate=False, algorithm=6, tip_refine=False, tip_min_size=.00015, recombine=False, extrude=False):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    source = CONTOURS/'measured_distance.csv'
    manifest = json.loads((CONTOURS/'contours.json').read_text())['measured_distance']
    if binary_hash(source) != manifest['export_sha256']:
        raise ValueError('Contour identity changed')
    reference = np.loadtxt(source, delimiter=',', skiprows=1)
    xy = resample_wall(reference, spacing_scale) if resample else reference[:-1]
    spec = {'source': str(source), 'source_sha256': binary_hash(source),
            'nominal_chord': 1., 'farfield_center': [.5, 0.], 'farfield_radius': 30.,
            'first_layer_height': 1e-5, 'layer_growth_ratio': 1.1, 'max_layer_thickness': .02,
            'fan_elements_per_pi': 7, 'body_polygon_vertices': len(xy),
            'wall_sampling': 'smooth arc-distance monitor, retaining LE/TE' if resample else 'all exported body vertices',
            'wall_spacing_scale': spacing_scale, 'relocate_2d_iterations': 5 if relocate else 0,
            'nose_cap_transition_refinement': tip_refine,
            'tip_transition_minimum_size': tip_min_size if tip_refine else None,
            'outer_mesh_recombine': recombine,
            'layer_construction': 'topological normal extrusion' if extrude else 'BoundaryLayer field',
            'development_quality_target_min_corner': .1 if relocate else None,
            'development_geometry_distance_target': 1e-5 if relocate else None,
            'max_reference_vertex_to_wall_distance': float(polygon_distance(reference[:-1], xy).max()),
            'max_wall_vertex_to_reference_distance': float(polygon_distance(xy, reference[:-1]).max()),
            'mesh_algorithm': algorithm, 'threads': 1, 'gmsh_required_version': '4.15.2',
            'limits': 'Initial pilot choices. Solved y+, transition resolution, mesh/domain sensitivity and aerodynamic accuracy unverified.'}
    (root/'spec.json').write_text(json.dumps(spec, indent=2)+'\n')
    sys.path.insert(0, str(PACKAGE)); import gmsh
    if gmsh.__version__ != '4.15.2':
        raise ValueError('Pinned Gmsh version required')
    gmsh.initialize(['e387_mesh', '-nopopup']); gmsh.logger.start()
    try:
        gmsh.model.add('e387_measured_pilot')
        for option, value in [('General.Terminal', 0), ('General.NumThreads', 1), ('Mesh.MaxNumThreads1D', 1),
                              ('Mesh.MaxNumThreads2D', 1), ('Mesh.Algorithm', algorithm),
                              ('Mesh.MeshSizeExtendFromBoundary', 0), ('Mesh.MshFileVersion', 2.2),
                              ('Mesh.BoundaryLayerFanElements', 7)]:
            gmsh.option.setNumber(option, value)
        geo = gmsh.model.geo
        tags = [geo.addPoint(float(x), float(y), 0, .003) for x, y in xy]
        curves = [geo.addLine(tags[i], tags[(i+1)%len(tags)]) for i in range(len(tags))]
        center = geo.addPoint(.5, 0, 0, 2.)
        outer = [geo.addPoint(x, y, 0, 2.) for x, y in [(30.5, 0), (.5, 30), (-29.5, 0), (.5, -30)]]
        arcs = [geo.addCircleArc(outer[i], center, outer[(i+1)%4]) for i in range(4)]
        fluid_surfaces = []
        if extrude:
            heights = np.cumsum(1e-5*1.1**np.arange(55))
            ext = geo.extrudeBoundaryLayer([(1, c) for c in curves], [1]*55, (-heights).tolist(), True)
            # Each surface follows its top curve; open line entities also
            # return lateral curves, unlike a single closed spline example.
            tops = [ext[i-1][1] for i, entity in enumerate(ext) if entity[0] == 2]
            fluid_surfaces = [tag for dim, tag in ext if dim == 2]
            inner_loop = geo.addCurveLoop(tops)
            spec['extruded_cumulative_heights'] = heights.tolist()
            (root/'spec.json').write_text(json.dumps(spec, indent=2)+'\n')
        else:
            inner_loop = geo.addCurveLoop(curves)
        surface = geo.addPlaneSurface([geo.addCurveLoop(arcs), inner_loop])
        fluid_surfaces.append(surface)
        geo.synchronize()
        if recombine:
            gmsh.option.setNumber('Mesh.RecombinationAlgorithm', 1)
            gmsh.model.mesh.setRecombine(2, surface)
        for curve in curves[:-1]:
            gmsh.model.mesh.setTransfiniteCurve(curve, 2)
        gmsh.model.mesh.setTransfiniteCurve(curves[-1], 14)
        for dim, entities, name in [(1, curves, 'Airfoil'), (1, arcs, 'Farfield'), (2, fluid_surfaces, 'Fluid')]:
            group = gmsh.model.addPhysicalGroup(dim, entities); gmsh.model.setPhysicalName(dim, group, name)
        field = gmsh.model.mesh.field
        bl = field.add('BoundaryLayer'); field.setNumbers(bl, 'CurvesList', curves)
        for option, value in [('Size', 1e-5), ('Ratio', 1.1), ('Thickness', .02), ('Quads', 1)]:
            field.setNumber(bl, option, value)
        field.setNumbers(bl, 'FanPointsList', [tags[0], tags[-1]])
        if not extrude:
            field.setAsBoundaryLayer(bl)
        distance = field.add('Distance'); field.setNumbers(distance, 'CurvesList', curves)
        field.setNumber(distance, 'Sampling', 4)
        threshold = field.add('Threshold'); field.setNumber(threshold, 'InField', distance)
        for option, value in [('SizeMin', .008), ('SizeMax', 2.), ('DistMin', .03), ('DistMax', 8.)]:
            field.setNumber(threshold, option, value)
        wake = field.add('Box')
        for option, value in [('VIn', .06), ('VOut', 2.), ('XMin', .95), ('XMax', 8.),
                              ('YMin', -.3), ('YMax', .3), ('Thickness', .4)]:
            field.setNumber(wake, option, value)
        fields = [threshold, wake]
        if tip_refine:
            tip_distance = field.add('Distance')
            field.setNumbers(tip_distance, 'PointsList', [tags[int(np.argmin(xy[:, 0]))], tags[0], tags[-1]])
            tip_size = field.add('Threshold'); field.setNumber(tip_size, 'InField', tip_distance)
            for option, value in [('SizeMin', tip_min_size), ('SizeMax', .008), ('DistMin', .022), ('DistMax', .08)]:
                field.setNumber(tip_size, option, value)
            # Outside the tip neighborhoods, recover the global background.
            field.setNumber(tip_size, 'StopAtDistMax', 1)
            fields.append(tip_size)
        background = field.add('Min'); field.setNumbers(background, 'FieldsList', fields); field.setAsBackgroundMesh(background)
        if not extrude:
            gmsh.write(str((root/'mesh.geo_unrolled').resolve()))
        else:
            (root/'generator_identity.json').write_text(json.dumps({
                'module': 'aero.e387_boundary_mesh', 'sha256': binary_hash(__file__),
                'scope': 'Topological boundary-layer entities are not serializable as GEO unrolled; replay Python construction and spec.'}, indent=2)+'\n')
        gmsh.model.mesh.generate(2)
        if relocate:
            gmsh.model.mesh.optimize('Relocate2D', niter=5)
        gmsh.write(str((root/'mesh.su2').resolve()))
        report = inspect_mesh(root/'mesh.su2')
        report.update({'mesh_sha256': binary_hash(root/'mesh.su2'),
                       'gmsh_version': gmsh.__version__, 'gmsh_python_sha256': binary_hash(PACKAGE/'gmsh.py'),
                       'gmsh_dll_sha256': binary_hash(PACKAGE/'gmsh-4.15.dll')})
        (root/'mesh_report.json').write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps(report, indent=2))
    except Exception as error:
        failure = {'status': 'failed', 'reason': str(error), 'geometry_mesh_screen_passed': False,
                   'cfd_mesh_accepted': False, 'aerodynamic_validated': False}
        if (root/'mesh.su2').exists():
            failure['mesh_sha256'] = binary_hash(root/'mesh.su2')
        (root/'mesh_report.json').write_text(json.dumps(failure, indent=2)+'\n')
        raise
    finally:
        (root/'mesher.log').write_text('\n'.join(gmsh.logger.get())+'\n')
        gmsh.logger.stop(); gmsh.finalize()


if __name__ == '__main__':
    campaign(sys.argv[1], resample='--resample' in sys.argv[2:],
             spacing_scale=.5 if '--half-spacing' in sys.argv[2:] else 1.,
             relocate='--relocate' in sys.argv[2:], algorithm=5 if '--delaunay' in sys.argv[2:] else 6,
             tip_refine='--tip-refine' in sys.argv[2:],
             tip_min_size=float(sys.argv[sys.argv.index('--tip-min-size')+1]) if '--tip-min-size' in sys.argv else .00015,
             recombine='--recombine' in sys.argv[2:], extrude='--extrude' in sys.argv[2:])
