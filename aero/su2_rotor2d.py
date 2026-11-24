"""2D three-blade rotating-rotor URANS cases in SU2 (whole-mesh rigid rotation).

Independent physics reference for the lifting-line route at high chord/radius.
Geometry: NACA 0021 (closed trailing edge) so the polar used by QBlade and the
CFD section are the same family; nondimensional chord c = 1, freestream U = 1.
Rotation is counterclockwise about +z, wind along +x, leading edge first.
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

SU2 = Path.home()/'AppData/Local/vawt-tools/SU2-8.6.0/bin/SU2_CFD.exe'
GMSH_DIR = Path(__import__('os').environ.get('GMSH_DIR', Path.home()/'AppData/Local/vawt-tools/gmsh-4.15.2'))


def naca00xx(t=.21, n=120):
    """Closed-TE NACA 4-digit symmetric profile, cosine-spaced, ordered TE->upper->LE->lower->TE (unit chord)."""
    beta = np.linspace(0, math.pi, n)
    x = .5*(1-np.cos(beta))
    y = 5*t*(.2969*np.sqrt(x)-.1260*x-.3516*x**2+.2843*x**3-.1036*x**4)
    upper = np.column_stack([x[::-1], y[::-1]])
    lower = np.column_stack([x[1:-1], -y[1:-1]])
    return np.vstack([upper, lower])


def blade_points(radius, azimuth_deg, pitch_le_out_deg, chord=1., t=.21, n=120):
    """Place one section: quarter chord on the circle, LE toward travel (CCW), pitched LE-outward."""
    phi = math.radians(azimuth_deg)
    rhat = np.array([math.cos(phi), math.sin(phi)])
    tang = np.array([-math.sin(phi), math.cos(phi)])
    th = math.radians(pitch_le_out_deg)
    fwd = math.cos(th)*tang+math.sin(th)*rhat
    nrm = np.array([-fwd[1], fwd[0]])
    qc = radius*rhat
    xy = naca00xx(t, n)
    # local x from LE (0) to TE (1): position = qc + (0.25 - x) c fwd + y c nrm
    return np.array([qc+(.25-px)*chord*fwd+py*chord*nrm for px, py in xy])


def cad_section_shapes(source, station, blades=3):
    """CAD horizontal section placed exactly as exported, scaled to unit chord, in the 2D rotor plane.

    Mapping (X, Y) = (z, x)/c keeps phi = atan2(x, z) = atan2(Y, X), so approved travel (+phi)
    is counterclockwise, matching ROTATION_RATE +z. Returns (shape_fn, qc_radius_in_chords, info).
    """
    data = json.loads(Path(source).read_text())
    st = data['stations'][station]
    xy = np.array(st['shape']['coordinates'], float)
    if np.allclose(xy[0], xy[-1]):
        xy = xy[:-1]
    le, te = np.array(st['leading_edge_m'])[[0, 2]], np.array(st['trailing_edge_m'])[[0, 2]]
    c = st['shape']['chord_m']
    ec = (te-le)/np.linalg.norm(te-le)
    n3 = np.array(st['strip_frame']['normal'])[[0, 2]]
    en = n3-ec*(n3@ec); en /= np.linalg.norm(en)
    glob = le+np.outer(xy[:, 0]*c, ec)+np.outer(xy[:, 1]*c, en)       # (x, z) metres
    plane = np.column_stack([glob[:, 1], glob[:, 0]])/c                  # (X, Y) chords
    te_index = int(np.argmax(np.linalg.norm(xy-xy[np.argmin(xy[:, 0])], axis=1)))
    plane = np.roll(plane, -te_index, axis=0)

    def shape_fn(b):
        a = 2*math.pi*b/blades
        rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        return plane@rot.T
    qc = (le+.25*(te-le))/c
    info = {'source': str(source), 'station': station, 'height_m': st['height_m'], 'chord_m': c,
            'qc_radius_m': float(np.linalg.norm(qc)*c), 'qc_radius_chords': float(np.linalg.norm(qc)),
            'geometry_hash': data.get('geometry_hash')}
    return shape_fn, float(np.linalg.norm(qc)), info


def build_mesh(folder, radius, pitch_deg, blades=3, chord=1., far_factor=40., surface_n=160,
               first_layer=5e-5, growth=1.18, layers=28, rotor_size=.12, far_size=None, shape_fn=None):
    """Gmsh unstructured mesh with blade boundary layers; writes mesh.su2 and mesh_report.json.

    shape_fn(b) -> (N, 2) closed contour of blade b starting at the trailing edge (not repeated),
    in mesh units; default: NACA 0021 placed by blade_points.
    """
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(GMSH_DIR))
    import gmsh
    gmsh.initialize(['rotor2d', '-nopopup'])
    try:
        gmsh.option.setNumber('General.Terminal', 0)
        gmsh.model.add('rotor2d')
        geo = gmsh.model.geo
        loops, curves_all = [], []
        for b in range(blades):
            pts = shape_fn(b) if shape_fn else blade_points(radius, 360*b/blades, pitch_deg, chord, n=surface_n//2+1)
            tags = [geo.addPoint(x, y, 0) for x, y in pts]
            le = int(np.argmin([np.hypot(*(p-pts[0])) * -1 for p in pts]))  # farthest from TE
            up = geo.addSpline(tags[:le+1])
            lo = geo.addSpline(tags[le:]+[tags[0]])
            curves_all += [up, lo]
            loops.append(geo.addCurveLoop([up, lo]))
        rf = far_factor*radius
        far = geo.addCircle(0, 0, 0, rf, angle1=0, angle2=2*math.pi) if False else None
        c0 = geo.addPoint(0, 0, 0)
        fp = [geo.addPoint(rf*math.cos(a), rf*math.sin(a), 0) for a in (0, math.pi/2, math.pi, 3*math.pi/2)]
        arcs = [geo.addCircleArc(fp[i], c0, fp[(i+1) % 4]) for i in range(4)]
        outer = geo.addCurveLoop(arcs)
        surf = geo.addPlaneSurface([outer]+loops)
        geo.synchronize()
        for c in curves_all:
            gmsh.model.mesh.setTransfiniteCurve(c, surface_n//2, 'Bump', .15)
        gmsh.model.addPhysicalGroup(1, curves_all, name='blades')
        gmsh.model.addPhysicalGroup(1, arcs, name='farfield')
        gmsh.model.addPhysicalGroup(2, [surf], name='fluid')
        bl = gmsh.model.mesh.field.add('BoundaryLayer')
        gmsh.model.mesh.field.setNumbers(bl, 'CurvesList', curves_all)
        gmsh.model.mesh.field.setNumber(bl, 'Size', first_layer*chord)
        gmsh.model.mesh.field.setNumber(bl, 'Ratio', growth)
        gmsh.model.mesh.field.setNumber(bl, 'NbLayers', layers)
        gmsh.model.mesh.field.setNumber(bl, 'Quads', 1)
        gmsh.model.mesh.field.setAsBoundaryLayer(bl)
        dist = gmsh.model.mesh.field.add('Distance')
        gmsh.model.mesh.field.setNumbers(dist, 'CurvesList', curves_all)
        near = gmsh.model.mesh.field.add('Threshold')
        gmsh.model.mesh.field.setNumber(near, 'InField', dist)
        gmsh.model.mesh.field.setNumber(near, 'SizeMin', chord/surface_n*2)
        gmsh.model.mesh.field.setNumber(near, 'SizeMax', rotor_size*chord)
        gmsh.model.mesh.field.setNumber(near, 'DistMin', .02*chord)
        gmsh.model.mesh.field.setNumber(near, 'DistMax', .5*chord)
        gmsh.model.mesh.field.setNumber(near, 'StopAtDistMax', 1)
        far_size = far_size or .15*rf
        centre = gmsh.model.mesh.field.add('Distance')
        gmsh.model.mesh.field.setNumbers(centre, 'PointsList', [c0])
        disc = gmsh.model.mesh.field.add('Threshold')
        gmsh.model.mesh.field.setNumber(disc, 'InField', centre)
        gmsh.model.mesh.field.setNumber(disc, 'SizeMin', rotor_size*chord)
        gmsh.model.mesh.field.setNumber(disc, 'SizeMax', far_size)
        gmsh.model.mesh.field.setNumber(disc, 'DistMin', 3*radius)
        gmsh.model.mesh.field.setNumber(disc, 'DistMax', rf)
        mn = gmsh.model.mesh.field.add('Min')
        gmsh.model.mesh.field.setNumbers(mn, 'FieldsList', [near, disc])
        gmsh.model.mesh.field.setAsBackgroundMesh(mn)
        for k in ('Mesh.MeshSizeExtendFromBoundary', 'Mesh.MeshSizeFromPoints', 'Mesh.MeshSizeFromCurvature'):
            gmsh.option.setNumber(k, 0)
        gmsh.option.setNumber('Mesh.Algorithm', 6)
        gmsh.model.mesh.generate(2)
        types, tags, _ = gmsh.model.mesh.getElements(2)
        n_cells = sum(len(t) for t in tags)
        ids = np.concatenate(tags)
        q = gmsh.model.mesh.getElementQualities(ids, 'minSJ')
        gmsh.write(str((folder/'mesh.su2').resolve()))
        report = {'gmsh_version': gmsh.__version__, 'cells': int(n_cells), 'nodes': len(gmsh.model.mesh.getNodes()[0]),
                  'min_scaled_jacobian': float(q.min()), 'radius': radius, 'pitch_le_out_deg': pitch_deg,
                  'chord': chord, 'chord_over_radius': chord/radius, 'blades': blades, 'farfield_radius': rf,
                  'first_layer': first_layer*chord, 'growth': growth, 'layers': layers, 'surface_nodes_per_side': surface_n//2,
                  'rotor_size': rotor_size*chord}
    finally:
        gmsh.finalize()
    report['mesh_sha256'] = hashlib.sha256((folder/'mesh.su2').read_bytes()).hexdigest()
    (folder/'mesh_report.json').write_text(json.dumps(report, indent=1)+'\n')
    return report


MACH = 0.05
T_INF = 288.15
GAMMA, R_GAS = 1.4, 287.058


def write_config(folder, radius, tsr, reynolds, dphi_deg=1., revolutions=10, inner_iter=20,
                 restart_iter=None, chord=1., cfl=5.):
    """Fully turbulent SA compressible URANS at freestream Mach 0.05, whole-mesh rigid rotation.

    Re = omega R c / nu (blade-speed chord Reynolds number). Mesh units are metres, chord 1 m.
    The incompressible solver diverged with RIGID_MOTION in every probe (see report), so the
    compressible solver is used at low Mach (blade Mach <= about 0.2).
    """
    u_inf = MACH*math.sqrt(GAMMA*R_GAS*T_INF)
    omega = tsr*u_inf/radius
    re_freestream = reynolds/tsr  # U c / nu with the same nu
    dt = math.radians(dphi_deg)/omega
    steps = int(round(revolutions*360/dphi_deg))
    cfg = f"""SOLVER= RANS
KIND_TURB_MODEL= SA
MATH_PROBLEM= DIRECT
RESTART_SOL= {'YES' if restart_iter else 'NO'}
MACH_NUMBER= {MACH}
AOA= 0.0
FREESTREAM_TEMPERATURE= {T_INF}
REYNOLDS_NUMBER= {re_freestream:.6e}
REYNOLDS_LENGTH= {chord}
REF_DIMENSIONALIZATION= DIMENSIONAL
FLUID_MODEL= STANDARD_AIR
VISCOSITY_MODEL= SUTHERLAND
REF_ORIGIN_MOMENT_X= 0.0
REF_ORIGIN_MOMENT_Y= 0.0
REF_ORIGIN_MOMENT_Z= 0.0
REF_LENGTH= 1.0
REF_AREA= 1.0
TIME_DOMAIN= YES
TIME_MARCHING= DUAL_TIME_STEPPING-2ND_ORDER
TIME_STEP= {dt:.10e}
MAX_TIME= {dt*steps*1.01:.6e}
TIME_ITER= {steps}
INNER_ITER= {inner_iter}
{'RESTART_ITER= '+str(restart_iter) if restart_iter else ''}
GRID_MOVEMENT= RIGID_MOTION
MOTION_ORIGIN= 0.0 0.0 0.0
ROTATION_RATE= 0.0 0.0 {omega:.10e}
MARKER_HEATFLUX= ( blades, 0.0 )
MARKER_FAR= ( farfield )
MARKER_PLOTTING= ( blades )
MARKER_MONITORING= ( blades )
NUM_METHOD_GRAD= GREEN_GAUSS
CFL_NUMBER= {cfl}
CFL_ADAPT= NO
LINEAR_SOLVER= FGMRES
LINEAR_SOLVER_PREC= ILU
LINEAR_SOLVER_ERROR= 1E-4
LINEAR_SOLVER_ITER= 20
CONV_NUM_METHOD_FLOW= ROE
LOW_MACH_CORR= YES
MUSCL_FLOW= YES
SLOPE_LIMITER_FLOW= VENKATAKRISHNAN
VENKAT_LIMITER_COEFF= 0.05
CONV_NUM_METHOD_TURB= SCALAR_UPWIND
MUSCL_TURB= NO
TIME_DISCRE_FLOW= EULER_IMPLICIT
TIME_DISCRE_TURB= EULER_IMPLICIT
CONV_FIELD= RMS_DENSITY
CONV_RESIDUAL_MINVAL= -8
CONV_STARTITER= 0
MESH_FILENAME= mesh.su2
MESH_FORMAT= SU2
SOLUTION_FILENAME= restart_flow.dat
RESTART_FILENAME= restart_flow.dat
OUTPUT_FILES= ( RESTART )
OUTPUT_WRT_FREQ= {int(round(360/dphi_deg))}
CONV_FILENAME= history
SCREEN_OUTPUT= ( TIME_ITER, INNER_ITER, RMS_DENSITY, RMS_NU_TILDE, MOMENT_Z )
HISTORY_OUTPUT= ( TIME_ITER, INNER_ITER, RMS_RES, AERO_COEFF, WALL_TIME )
SCREEN_WRT_FREQ_INNER= 1000
SCREEN_WRT_FREQ_TIME= 36
"""
    folder = Path(folder)
    (folder/'case.cfg').write_text(cfg)
    case = {'solver': 'compressible_RANS_SA', 'mach': MACH, 'radius': radius, 'tsr': tsr,
            'reynolds_omegaRc': reynolds, 'reynolds_freestream': re_freestream, 'omega': omega,
            'dt': dt, 'dphi_deg': dphi_deg, 'steps': steps, 'steps_per_rev': int(round(360/dphi_deg)),
            'inner_iter': inner_iter, 'cfl': cfl, 'chord': chord, 'U': u_inf}
    (folder/'case.json').write_text(json.dumps(case, indent=1)+'\n')
    return case


def run(folder, threads=8, timeout=None):
    folder = Path(folder)
    started = time.time()
    with (folder/'solver.log').open('w') as log:
        proc = subprocess.run([str(SU2), '-t', str(threads), 'case.cfg'], cwd=folder, stdout=log,
                              stderr=subprocess.STDOUT, timeout=timeout)
    return {'returncode': proc.returncode, 'wall_s': time.time()-started, 'threads': threads}


def read_history(folder):
    import csv
    path = Path(folder)/'history.csv'
    rows = list(csv.reader(path.open()))
    head = [h.strip().strip('"') for h in rows[0]]
    data = np.array([[float(x) for x in r] for r in rows[1:] if r])
    return head, data


def power_coefficient(folder, revolutions=3):
    """Mean Cp over the last N full revolutions from CMz (moment about origin, refs = 1)."""
    case = json.loads((Path(folder)/'case.json').read_text())
    head, data = read_history(folder)
    cmz = data[:, head.index('CMz')]
    n = case['steps_per_rev']
    # CMz = Mz / (0.5 rho U^2 A_ref L_ref), A_ref = L_ref = 1 m (per metre span). CCW rotation:
    # driving torque is +Mz. Cp = Mz omega / (0.5 rho U^3 2R) = CMz omega / (U 2R).
    cp = cmz*case['omega']/(case['U']*2*case['radius'])
    def window(k):
        seg = cp[len(cp)-k*n:len(cp)-(k-1)*n] if k > 1 else cp[-n:]
        return float(seg.mean())
    revs_done = len(cp)//n
    per_rev = [float(cp[i*n:(i+1)*n].mean()) for i in range(revs_done)]
    last = float(cp[-revolutions*n:].mean())
    prev = float(cp[-2*revolutions*n:-revolutions*n].mean()) if len(cp) >= 2*revolutions*n else None
    return {'cp_last': last, 'cp_prev': prev, 'per_revolution': per_rev, 'revolutions_done': revs_done}
