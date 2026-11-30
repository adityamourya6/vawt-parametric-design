"""2D sliding-mesh Fluent case for the measured H-rotor (Weber et al.; plans/FLUENT_VALIDATION_DRAFT.md Step B).

Geometry: 3 straight NACA 0018 blades, c = 0.05 m, quarter chord on R = 0.10 m, zero pitch, rotating
counter-clockwise inside a disc of radius 1.5 R. A stationary channel surrounds it: inlet at x = -10 D, outlet at
x = +20 D, symmetry walls at y = +/-10 D. The disc and the channel are meshed separately, so the two interface
circles do not share nodes (a non-conformal mesh interface is created in Fluent).

Mesh written in native Fluent ASCII format with the face-based writer verified by reading e387.msh in Fluent 2026 R1.
Usage: python -m aero.fluent_rotor2d mesh <folder>
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from aero.su2_rotor2d import GMSH_DIR, blade_points

R, CHORD, BLADES, T = .10, .05, 3, .18
D = 2*R
R_DISC = 1.5*R
X_IN, X_OUT, Y_SIDE = -10*D, 20*D, 10*D
# Fluent boundary condition codes (mesh file format): 2 interior, 3 wall, 5 pressure-outlet, 7 symmetry,
# 10 velocity-inlet, 24 interface.
BC = {'interior': 2, 'wall': 3, 'pressure-outlet': 5, 'symmetry': 7, 'velocity-inlet': 10, 'interface': 24}


def build(folder, surface_n=200, first_layer=8e-6, growth=1.15, layers=30, blade_far=.004, disc_size=.006,
          far_size=.25):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(GMSH_DIR))
    import gmsh
    gmsh.initialize(['fr2d', '-nopopup'])
    try:
        gmsh.option.setNumber('General.Terminal', 0)
        gmsh.model.add('fr2d')
        geo = gmsh.model.geo
        c0 = geo.addPoint(0, 0, 0)

        def circle(r):
            p = [geo.addPoint(r*math.cos(a), r*math.sin(a), 0) for a in (0, math.pi/2, math.pi, 3*math.pi/2)]
            return [geo.addCircleArc(p[i], c0, p[(i+1) % 4]) for i in range(4)]
        # rotor disc (own circle) with blade holes
        blade_curves, loops = [], []
        for b in range(BLADES):
            pts = blade_points(R, 360*b/BLADES, 0., CHORD, t=T, n=surface_n//2+1)
            tags = [geo.addPoint(x, y, 0) for x, y in pts]
            le = int(np.argmax([np.hypot(*(p-pts[0])) for p in pts]))
            up, lo = geo.addSpline(tags[:le+1]), geo.addSpline(tags[le:]+[tags[0]])
            blade_curves += [up, lo]
            loops.append(geo.addCurveLoop([up, lo]))
        disc_arcs = circle(R_DISC)
        rotor = geo.addPlaneSurface([geo.addCurveLoop(disc_arcs)]+loops)
        # stationary channel with its own (geometrically coincident) circle
        hole_arcs = circle(R_DISC)
        q = [geo.addPoint(x, y, 0) for x, y in ((X_IN, -Y_SIDE), (X_OUT, -Y_SIDE), (X_OUT, Y_SIDE), (X_IN, Y_SIDE))]
        bottom, outlet, top, inlet = (geo.addLine(q[i], q[(i+1) % 4]) for i in range(4))
        stator = geo.addPlaneSurface([geo.addCurveLoop([bottom, outlet, top, inlet]), geo.addCurveLoop(hole_arcs)])
        geo.synchronize()
        for c in blade_curves:
            gmsh.model.mesh.setTransfiniteCurve(c, surface_n//2, 'Bump', .15)
        n_arc = int(math.pi/2*R_DISC/disc_size)
        for c in disc_arcs+hole_arcs:
            gmsh.model.mesh.setTransfiniteCurve(c, n_arc)
        groups = {'blades': (1, blade_curves), 'interface-rotor': (1, disc_arcs), 'interface-stator': (1, hole_arcs),
                  'inlet': (1, [inlet]), 'outlet': (1, [outlet]), 'symmetry': (1, [bottom, top]),
                  'rotor': (2, [rotor]), 'stator': (2, [stator])}
        for name, (dim, tags) in groups.items():
            gmsh.model.addPhysicalGroup(dim, tags, name=name)
        f = gmsh.model.mesh.field
        bl = f.add('BoundaryLayer')
        f.setNumbers(bl, 'CurvesList', blade_curves)
        f.setNumber(bl, 'Size', first_layer); f.setNumber(bl, 'Ratio', growth)
        f.setNumber(bl, 'NbLayers', layers); f.setNumber(bl, 'Quads', 1)
        f.setAsBoundaryLayer(bl)
        dist = f.add('Distance'); f.setNumbers(dist, 'CurvesList', blade_curves)
        near = f.add('Threshold')
        f.setNumber(near, 'InField', dist); f.setNumber(near, 'SizeMin', CHORD/surface_n*2)
        f.setNumber(near, 'SizeMax', disc_size); f.setNumber(near, 'DistMin', .02*CHORD)
        f.setNumber(near, 'DistMax', .5*CHORD); f.setNumber(near, 'StopAtDistMax', 1)
        cen = f.add('Distance'); f.setNumbers(cen, 'PointsList', [c0])
        wake = f.add('Box')       # refined wake behind the rotor
        f.setNumber(wake, 'VIn', 2.5*disc_size); f.setNumber(wake, 'VOut', far_size)
        f.setNumber(wake, 'XMin', -R_DISC); f.setNumber(wake, 'XMax', 6*D)
        f.setNumber(wake, 'YMin', -1.5*R_DISC); f.setNumber(wake, 'YMax', 1.5*R_DISC)
        f.setNumber(wake, 'Thickness', 2*D)
        grow = f.add('Threshold')
        f.setNumber(grow, 'InField', cen); f.setNumber(grow, 'SizeMin', disc_size)
        f.setNumber(grow, 'SizeMax', far_size); f.setNumber(grow, 'DistMin', R_DISC)
        f.setNumber(grow, 'DistMax', 8*D)
        mn = f.add('Min'); f.setNumbers(mn, 'FieldsList', [near, wake, grow]); f.setAsBackgroundMesh(mn)
        for k in ('Mesh.MeshSizeExtendFromBoundary', 'Mesh.MeshSizeFromPoints', 'Mesh.MeshSizeFromCurvature'):
            gmsh.option.setNumber(k, 0)
        gmsh.option.setNumber('Mesh.Algorithm', 6)
        gmsh.model.mesh.generate(2)
        mesh = extract(gmsh, groups)
        q = gmsh.model.mesh.getElementQualities(np.concatenate(gmsh.model.mesh.getElements(2)[1]), 'minSJ')
        report = {'cells': len(mesh['cells']), 'nodes': len(mesh['points']), 'min_scaled_jacobian': float(q.min()),
                  'cells_per_zone': {z: int(sum(1 for c in mesh['cell_zone'] if c == z)) for z in ('rotor', 'stator')},
                  'first_layer_m': first_layer, 'growth': growth, 'layers': layers, 'surface_n': surface_n,
                  'disc_size_m': disc_size, 'far_size_m': far_size, 'domain': [X_IN, X_OUT, Y_SIDE], 'r_disc_m': R_DISC}
    finally:
        gmsh.finalize()
    counts = write_fluent(folder/'rotor.msh', mesh)
    report.update(counts)
    (folder/'mesh_report.json').write_text(json.dumps(report, indent=1)+'\n')
    return report


def extract(gmsh, groups):
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    index = {int(t): i for i, t in enumerate(tags)}
    points = np.asarray(xyz).reshape(-1, 3)[:, :2]
    cells, cell_zone = [], []
    for zone in ('rotor', 'stator'):
        for surf in groups[zone][1]:
            etypes, _, enodes = gmsh.model.mesh.getElements(2, surf)
            for et, nodes in zip(etypes, enodes):
                k = {2: 3, 3: 4}[int(et)]
                for row in np.asarray(nodes, int).reshape(-1, k):
                    cells.append([index[int(n)] for n in row]); cell_zone.append(zone)
    edges = {}
    for name, (dim, ctags) in groups.items():
        if dim != 1:
            continue
        for c in ctags:
            etypes, _, enodes = gmsh.model.mesh.getElements(1, c)
            for nodes in enodes:
                for a, b in np.asarray(nodes, int).reshape(-1, 2):
                    edges[(min(index[int(a)], index[int(b)]), max(index[int(a)], index[int(b)]))] = name
    return {'points': points, 'cells': cells, 'cell_zone': cell_zone, 'boundary': edges}


ZONES = [('rotor-interior', 'interior', 'rotor'), ('stator-interior', 'interior', 'stator'),
         ('blades', 'wall', None), ('inlet', 'velocity-inlet', None), ('outlet', 'pressure-outlet', None),
         ('symmetry', 'symmetry', None), ('interface-rotor', 'interface', None), ('interface-stator', 'interface', None)]


def write_fluent(path, mesh):
    """Native Fluent ASCII mesh: two cell zones, interior zones per cell zone, boundary zones per physical group."""
    P, cells, cz = mesh['points'], mesh['cells'], mesh['cell_zone']
    for i, c in enumerate(cells):                     # enforce counter-clockwise cells
        x = P[c]
        area2 = np.sum(x[:, 0]*np.roll(x[:, 1], -1)-np.roll(x[:, 0], -1)*x[:, 1])
        if area2 < 0:
            cells[i] = c[::-1]
    # order cells by zone so each cell zone is a contiguous id range
    order = sorted(range(len(cells)), key=lambda i: cz[i] != 'rotor')
    cells = [cells[i] for i in order]; cz = [cz[i] for i in order]
    faces = {}
    for cid, nodes in enumerate(cells, 1):
        for a, b in zip(nodes, nodes[1:]+nodes[:1]):
            key = (min(a, b), max(a, b))
            if key in faces:
                x, y, c0, c1 = faces[key]
                if c1:
                    raise ValueError('non-manifold face')
                faces[key] = (x, y, c0, cid)
            else:
                faces[key] = (a, b, cid, 0)
    zones = {z[0]: [] for z in ZONES}
    bnd = dict(mesh['boundary'])
    for key, (a, b, c0, c1) in faces.items():
        label = bnd.pop(key, None)
        if label is None:
            if not c1:
                raise ValueError(f'unlabelled boundary face {key}')
            zones[f'{cz[c0-1]}-interior'].append((a+1, b+1, c0, c1))
        else:
            if c1:
                raise ValueError(f'labelled face {label} is internal')
            zones[label].append((a+1, b+1, c0, 0))
    if bnd:
        raise ValueError(f'{len(bnd)} boundary edges without a cell')
    n_rotor = sum(1 for z in cz if z == 'rotor')
    nfaces = sum(len(v) for v in zones.values())
    with open(path, 'w', encoding='ascii', newline='\n') as out:
        out.write('(0 "H-rotor 2D sliding mesh, metres")\n(2 2)\n')
        out.write(f'(10 (0 1 {len(P):x} 0 2))\n(12 (0 1 {len(cells):x} 0))\n(13 (0 1 {nfaces:x} 0))\n')
        out.write(f'(10 (1 1 {len(P):x} 1 2)(\n')
        for x, y in P:
            out.write(f'{x:.17g} {y:.17g}\n')
        out.write('))\n')
        for zid, (lo, hi) in ((2, (1, n_rotor)), (3, (n_rotor+1, len(cells)))):
            out.write(f'(12 ({zid:x} {lo:x} {hi:x} 1 0)(\n')
            for row in cells[lo-1:hi]:
                out.write({3: '1\n', 4: '3\n'}[len(row)])
            out.write('))\n')
        start, zid, names = 1, 4, []
        for name, kind, _ in ZONES:
            fs = zones[name]
            if not fs:
                raise ValueError(f'empty face zone {name}')
            end = start+len(fs)-1
            out.write(f'(13 ({zid:x} {start:x} {end:x} {BC[kind]:x} 2)(\n')
            for a, b, c0, c1 in fs:
                out.write(f'{a:x} {b:x} {c0:x} {c1:x}\n')
            out.write('))\n')
            names.append((zid, kind, name)); start, zid = end+1, zid+1
        out.write('(45 (2 fluid rotor 1)())\n(45 (3 fluid stator 1)())\n')
        for zid, kind, name in names:
            out.write(f'(45 ({zid} {kind} {name} 1)())\n')
    return {'faces': {k: len(v) for k, v in zones.items()}, 'rotor_cells': n_rotor}


if __name__ == '__main__':
    if sys.argv[1] == 'mesh':
        print(json.dumps(build(sys.argv[2]), indent=1))
