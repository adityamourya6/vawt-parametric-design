"""Blade-only 3D rotor solids for CFD, lofted (OpenCASCADE via Gmsh) through the same sections QBlade uses.

Preregistration: output/rotor_validation/20261121/fluent3d/PREREGISTRATION.md
- Project designs: accepted CAD-derived sections (17 stations/blade), heights along y (rotation axis -y), blades
  repeated at blade_phase_offsets_rad about the axis.
- Cheng et al. 2017 validation rotor: straight-chord NACA 0018 (c 0.10, R 0.21, H 0.54), 4 blades, 70 deg helix.
Usage: python -m aero.rotor3d_geometry <design|cheng> <out.step>
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

from aero import profile_polars as pp
from aero.low_re_measured_check import naca00xx_contour
from aero.su2_rotor2d import GMSH_DIR

SECTIONS = Path('output/aero_foundation/20261109/accepted_sections')


TE_CUT = .995      # trailing edge blunted at 99.5% chord (meshing practice; declared deviation)


def blunt(xy, cut=TE_CUT):
    """Unit-chord contour (TE first, closed or not) -> open contour from upper TE cut to lower TE cut.
    The wire is closed later by a straight trailing-edge segment."""
    xy = np.asarray(xy, float)
    if np.allclose(xy[0], xy[-1]):
        xy = xy[:-1]
    le = int(np.argmin(xy[:, 0]))
    a, b = xy[:le+1], xy[le:]                      # TE->LE (first side), LE->TE (second side)
    ya, yb = np.interp(cut, a[::-1, 0], a[::-1, 1]), np.interp(cut, b[:, 0], b[:, 1])
    a = np.vstack([[cut, ya], a[a[:, 0] < cut]])
    b = np.vstack([b[b[:, 0] < cut], [cut, yb]])
    return np.vstack([a, b[1:]])


def _rot_y(P, ang):
    c, s = math.cos(ang), math.sin(ang)
    return np.column_stack([c*P[:, 0]+s*P[:, 2], P[:, 1], -s*P[:, 0]+c*P[:, 2]])


def design_blades(name, sharp=False):
    src = SECTIONS/f'{name}.json'
    d = json.loads(src.read_text())
    blade = []
    for s in range(len(d['stations'])):
        xy, st = pp.section(s, src)
        xy = xy[:-1] if (sharp and np.allclose(xy[0], xy[-1])) else (xy if sharp else blunt(xy))
        le, te = np.array(st['leading_edge_m'])[[0, 2]], np.array(st['trailing_edge_m'])[[0, 2]]
        c = st['shape']['chord_m']
        ec = (te-le)/np.linalg.norm(te-le)
        n3 = np.array(st['strip_frame']['normal'])[[0, 2]]
        en = n3-ec*(n3@ec); en /= np.linalg.norm(en)
        g = le+np.outer(xy[:, 0]*c, ec)+np.outer(xy[:, 1]*c, en)      # same transform as pp.global_contour
        y = st['leading_edge_m'][1]
        blade.append(np.column_stack([g[:, 0], np.full(len(g), y), g[:, 1]]))
    return [[_rot_y(P, ph) for P in blade] for ph in d['blade_phase_offsets_rad']]


def cheng_blades(n_st=21):
    c, R, H, phase, N = .10, .21, .54, math.radians(70.), 4
    f = blunt(naca00xx_contour(.18))
    blade = []
    for h in np.linspace(0., H, n_st):
        th = phase*h/H
        er, et = np.array([math.sin(th), math.cos(th)]), np.array([math.cos(th), -math.sin(th)])
        xz = np.outer(R-f[:, 1]*c, er)+np.outer((.25-f[:, 0])*c, et)
        blade.append(np.column_stack([xz[:, 0], np.full(len(xz), h), xz[:, 1]]))
    return [[_rot_y(P, 2*math.pi*k/N) for P in blade] for k in range(N)]


def build_step(blades, out):
    sys.path.insert(0, str(GMSH_DIR))
    import gmsh
    gmsh.initialize(['rotor3d', '-nopopup'])
    try:
        gmsh.option.setNumber('General.Terminal', 0)
        gmsh.model.add('rotor3d')
        occ = gmsh.model.occ
        vols = []
        for sections in blades:
            wires = []
            for P in sections:
                pts = [occ.addPoint(*p) for p in P]
                sp = occ.addSpline(pts)                      # open profile, upper TE cut -> LE -> lower TE cut
                te = occ.addLine(pts[-1], pts[0])            # blunt trailing edge
                wires.append(occ.addWire([sp, te]))
            out_dimtags = occ.addThruSections(wires, makeSolid=True, makeRuled=False)
            vols += [t for d, t in out_dimtags if d == 3]
        occ.synchronize()
        info = {'blades': len(vols), 'volumes_m3': [occ.getMass(3, v) for v in vols]}
        bb = gmsh.model.getBoundingBox(-1, -1)
        info['bbox_m'] = bb
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        gmsh.write(str(out))
        return info
    finally:
        gmsh.finalize()


def naca_closed(t, n=161):
    """NACA 00xx with a closed (sharp) trailing edge (-0.1036 -> -0.1015), TE first, upper side first, not repeated."""
    beta = np.linspace(0, math.pi, n)
    x = .5*(1-np.cos(beta))
    y = 5*t*(.2969*np.sqrt(x)-.1260*x-.3516*x**2+.2843*x**3-.1015*x**4)
    return np.vstack([np.column_stack([x[::-1], y[::-1]]), np.column_stack([x[1:-1], -y[1:-1]])])


def cheng_blades_sharp(n_st=21):
    """Cheng rotor sections with a sharp trailing edge (amendment after the blunt strip failed to surface-mesh)."""
    c, R, H, phase, N = .10, .21, .54, math.radians(70.), 4
    f = naca_closed(.18)
    blade = []
    for h in np.linspace(0., H, n_st):
        th = phase*h/H
        er, et = np.array([math.sin(th), math.cos(th)]), np.array([math.cos(th), -math.sin(th)])
        xz = np.outer(R-f[:, 1]*c, er)+np.outer((.25-f[:, 0])*c, et)
        blade.append(np.column_stack([xz[:, 0], np.full(len(xz), h), xz[:, 1]]))
    return [[_rot_y(P, 2*math.pi*k/N) for P in blade] for k in range(N)]


def _wire(occ, P, sharp):
    pts = [occ.addPoint(*p) for p in P]
    if not sharp:                                       # blunt: spline + straight TE segment
        return occ.addWire([occ.addSpline(pts), occ.addLine(pts[-1], pts[0])])
    le = len(P)//2                                      # sharp: upper TE->LE and lower LE->TE splines sharing LE, TE
    return occ.addWire([occ.addSpline(pts[:le+1]), occ.addSpline(pts[le:]+[pts[0]])])


def build_domain(blades, out, R, H, chord, sharp=False, ruled=False):
    """Two fluid bodies for a sliding-mesh CFD (preregistered domain, fluent3d/PREREGISTRATION.md):
    rotor = cylinder (radius 1.5 R, y from -chord to H + chord) minus the blades;
    stator = box (x from -10 R to +20 R, z within +/-10 R, y from -3 H to +4 H) minus the cylinder.
    The two bodies are NOT fragmented, so their cylinder faces stay separate (a non-conformal interface).
    Flow is along +x; the rotation axis is y."""
    sys.path.insert(0, str(GMSH_DIR))
    import gmsh
    gmsh.initialize(['domain3d', '-nopopup'])
    try:
        gmsh.option.setNumber('General.Terminal', 0)
        gmsh.model.add('domain3d')
        occ = gmsh.model.occ
        bl = []
        for sections in blades:
            wires = [_wire(occ, P, sharp) for P in sections]
            bl += [t for d, t in occ.addThruSections(wires, makeSolid=True, makeRuled=ruled) if d == 3]
        rc, y0, hc = 1.5*R, -chord, H+2*chord
        cyl = occ.addCylinder(0, y0, 0, 0, hc, 0, rc)
        rotor, _ = occ.cut([(3, cyl)], [(3, b) for b in bl], removeTool=True)
        cyl2 = occ.addCylinder(0, y0, 0, 0, hc, 0, rc)
        box = occ.addBox(-10*R, -3*H, -10*R, 30*R, 7*H, 20*R)
        stator, _ = occ.cut([(3, box)], [(3, cyl2)], removeTool=True)
        # Fragment so rotor and stator SHARE the cylinder faces: Fluent Meshing then separates the two regions
        # correctly, and the shared faces are typed 'interface' (a sliding-mesh interface pair in the solver).
        occ.fragment(rotor, stator)
        occ.synchronize()
        vols = sorted(occ.getEntities(3), key=lambda d: gmsh.model.occ.getMass(*d))
        rotor, stator = [vols[0]], [vols[-1]]          # rotor air is far smaller than the stator box
        # Gmsh writes STEP in millimetres; scale by 1000 so the file's mm values equal the true metres.
        occ.dilate(occ.getEntities(3), 0, 0, 0, 1000, 1000, 1000)
        occ.synchronize()
        info = {'rotor_volumes': [t for d, t in rotor if d == 3], 'stator_volumes': [t for d, t in stator if d == 3],
                'rotor_cylinder': {'radius_m': rc, 'y0_m': y0, 'height_m': hc},
                'box_m': [-10*R, 20*R, -3*H, 4*H, -10*R, 10*R], 'blades': len(blades), 'loft': 'ruled' if ruled else 'smooth'}
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        gmsh.write(str(out))
        Path(out).with_suffix('.json').write_text(json.dumps(info, indent=1)+chr(10))   # read by the mesh region check
        return info
    finally:
        gmsh.finalize()


if __name__ == '__main__':
    which, out = sys.argv[1], sys.argv[2]
    blades = cheng_blades() if which == 'cheng' else design_blades(which)
    if len(sys.argv) > 3 and sys.argv[3] == 'domain_sharp' and which == 'cheng':
        print(json.dumps(build_domain(cheng_blades_sharp(), out, .21, .54, .10, sharp=True), indent=1))
    elif len(sys.argv) > 3 and sys.argv[3] == 'domain_sharp':
        d = json.loads((SECTIONS/f'{which}.json').read_text())
        R, H = d['reference_geometry']['radius_m'], d['active_blade_height_m']
        chord = max(s['shape']['chord_m'] for s in d['stations'])
        print(json.dumps(build_domain(design_blades(which, sharp=True), out, R, H, chord, sharp=True), indent=1))
    elif len(sys.argv) > 3 and sys.argv[3] == 'domain':
        if which == 'cheng':
            R, H, chord = .21, .54, .10
        else:
            d = json.loads((SECTIONS/f'{which}.json').read_text())
            R, H = d['reference_geometry']['radius_m'], d['active_blade_height_m']
            chord = max(s['shape']['chord_m'] for s in d['stations'])
        print(json.dumps(build_domain(blades, out, R, H, chord), indent=1))
    else:
        print(json.dumps(build_step(blades, out), indent=1))
