"""Fluent strut pilot (output/rotor_validation/20261123/strut_pilot/PREREGISTRATION.md): baseline WITH support arms
and shaft, TSR 1.25, same set-up as the blades-only GPU baseline, to measure the real strut loss in our CFD.

Geometry: output/cad_exports/20261123/baseline/baseline_full.step (blades + 6 arms + shaft/hubs + base).
- The base lies wholly below the rotating zone and is left out.
- The shaft is cut 5 mm above the rotating-zone floor (it must not cross the sliding interface); its lower part, which
  would sit in the stationary zone, is left out. Stated deviation.
- Domain: identical to the blades-only design runs (aero/rotor3d_geometry.build_domain): rotor cylinder radius 1.5 R,
  y from -chord to H + chord; stator box; shared cylinder faces become the sliding interface.
Waits until the 3-design queue (aero.fluent3d_queue_three) has finished, then meshes, prepares and runs.
Usage: python -m aero.fluent3d_strut_pilot [geometry-only]
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from aero import fluent3d_queue as fq
from aero.su2_rotor2d import GMSH_DIR

ROOT = fq.ROOT
D = ROOT/'output/rotor_validation/20261123/strut_pilot'
NAME = 'basestrut'
FULL = ROOT/'output/cad_exports/20261123/baseline/baseline_full.step'
SRC = ROOT/'output/aero_foundation/20261109/accepted_sections/doe1105base.json'
TSR = 1.25
SHAFT_GAP_MM = 5.

fq.D, fq.SECTIONS, fq.STATUS = D, D/'sections', D/'queue_status.json'


def domain():
    step = D/'geometry'/f'{NAME}_domain_sharp.step'
    if step.exists():
        return json.loads((D/'geometry'/'domain.json').read_text())
    fq.SECTIONS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, fq.SECTIONS/f'{NAME}.json')          # same R, H, chord as the blades-only baseline
    R, H, chord = (v*1000 for v in fq.dims(NAME))
    sys.path.insert(0, str(GMSH_DIR))
    import gmsh
    gmsh.initialize(['strutpilot', '-nopopup'])
    try:
        gmsh.option.setNumber('General.Terminal', 0)
        gmsh.model.add('strutpilot')
        occ = gmsh.model.occ
        parts = occ.importShapes(str(FULL))
        occ.synchronize()
        vols = [t for d, t in parts if d == 3]
        info = {'imported_solids': len(vols)}
        rc, y0, hc = 1.5*R, -chord, H+2*chord
        keep, dropped = [], []
        for v in vols:
            x0, ya, z0, x1, yb, z1 = occ.getBoundingBox(3, v)
            (dropped if yb < y0 else keep).append(v)          # base: entirely below the rotating zone
        info['dropped_below_zone'] = len(dropped)
        occ.remove([(3, v) for v in dropped], recursive=True)
        # cut everything that reaches below the zone (the shaft) at y0 + gap
        trim = occ.addBox(-rc, y0+SHAFT_GAP_MM, -rc, 2*rc, hc, 2*rc)
        inside, _ = occ.intersect([(3, v) for v in keep], [(3, trim)], removeObject=True, removeTool=True)
        tools, _ = occ.fuse([inside[0]], inside[1:]) if len(inside) > 1 else (inside, None)
        cyl = occ.addCylinder(0, y0, 0, 0, hc, 0, rc)
        rotor, _ = occ.cut([(3, cyl)], tools, removeTool=True)
        cyl2 = occ.addCylinder(0, y0, 0, 0, hc, 0, rc)
        box = occ.addBox(-10*R, -3*H, -10*R, 30*R, 7*H, 20*R)
        stator, _ = occ.cut([(3, box)], [(3, cyl2)], removeTool=True)
        occ.fragment(rotor, stator)
        occ.synchronize()
        v = sorted(occ.getEntities(3), key=lambda e: occ.getMass(*e))
        info.update({'fluid_volumes': len(v), 'rotor_air_m3': occ.getMass(*v[0])*1e-9, 'stator_air_m3': occ.getMass(*v[-1])*1e-9,
                     'rotor_cylinder_mm': {'radius': rc, 'y0': y0, 'height': hc}, 'shaft_cut_y_mm': y0+SHAFT_GAP_MM,
                     'wall_surfaces': len(gmsh.model.getBoundary([v[0]], oriented=False))})
        step.parent.mkdir(parents=True, exist_ok=True)
        gmsh.write(str(step))
    finally:
        gmsh.finalize()
    (D/'geometry'/'domain.json').write_text(json.dumps(info, indent=1)+'\n')
    return info


def wait_for_queue():
    while any('fluent3d_queue_three' in c for _, c in fq._procs('python.exe')):
        time.sleep(120)


def main(geometry_only=False):
    D.mkdir(parents=True, exist_ok=True)
    (D/'runs').mkdir(exist_ok=True)
    info = domain()
    fq.log(geometry=info)
    if geometry_only:
        return
    fq.log(stage='waiting for the 3-design queue to finish')
    wait_for_queue()
    fq.log(stage='meshing baseline with struts')
    msh, size = fq.mesh(NAME)
    fq.log(mesh_used=f'{size} mm')
    case = fq.prepare(NAME, msh)
    fq.log(stage=f'run {NAME} TSR {TSR}')
    ok = fq.run(NAME, case, TSR)
    s = json.loads((D/f'runs/{NAME}_tsr{TSR}_gpu/status.json').read_text()) if ok else {}
    base = json.loads((ROOT/f'output/rotor_validation/20261121/fluent3d/runs/doe1105base_tsr{TSR}_gpu/status.json').read_text())
    q = json.loads((ROOT/'output/screening/strut_sensitivity/results.json').read_text())
    res = {'label': '3D CFD on the GPU solver, not validated; same set-up as the blades-only baseline',
           'complete': ok, 'with_struts_cp_last3': s.get('cp_last3'), 'blades_only_cp_last3': base['cp_last3'],
           'fluent_strut_loss_cp': (base['cp_last3']-s['cp_last3']) if ok else None,
           'qblade_strut_loss_cp': {'naca0021': q['naca0021']['arm_loss_cp'], 'cd008': q['cd008']['arm_loss_cp']},
           'mesh': f'{size} mm'}
    (D/'results.json').write_text(json.dumps(res, indent=1)+'\n')
    fq.log(result=res)


if __name__ == '__main__':
    main('geometry-only' in sys.argv)
