"""Full rotor CAD for any design: blade, all blades, and blades + support arms + central shaft/hubs + base.

- Blade: direct-G1 surface law (helical_direct_surface.build_solid), the same law QBlade and the optimiser use.
- Arms: MATHEMATICAL_MODEL.md section 7 equations (station y_L = 59.861 mm, y_U = y_L + 300 mm; ellipse 15 x 4 mm;
  tangential offset d = 3.3495 mm; heading psi = theta(y/H) + delta_h, delta_h = -20.0416 deg), a 170 mm blank
  started inside the hub, cut by the central body and the target blade, keeping the hub-connected piece.
- Central shaft/hubs: copied from the verified supported baseline (SolidWorks export, read-only), unchanged.
- Base: the preserved native base part, placed by the verified assembly transform (195 mm below the rotor origin).
Checks per arm: contact gap with the blade and the hub, no overlap volume. The baseline arms are compared with
the verified SolidWorks arms (volume). Writes output/cad_exports/20261123/<name>/<name>_{blade,rotor,full}.step.
Usage: python tools/build_full_cad.py
"""
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/'tools'))
from aero.geometry import make_law                    # noqa: E402
from helical_direct_surface import build_solid         # noqa: E402
from profile_placement import twist_angle_deg          # noqa: E402

from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeWire, BRepBuilderAPI_Transform
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Compound
from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Elips, gp_Pnt, gp_Trsf, gp_Vec

OUT = ROOT/'output/cad_exports/20261123'
REF = ROOT/'output/cad_exports/reference'
LIMIT = json.loads((ROOT/'designs/approved_parameter_bounds.json').read_text())['outer_radius_limit_mm']
Y_L, A_E, B_E, D_T, DELTA_H, BLANK = 59.86123084621727, 15., 4., 3.349509482351465, -20.041630746134658, 170.
BASE_DROP = 195.0          # verified assembly: base origin 0.19500 m below the rotor origin, no rotation
REF_ARM_VOL = {'lower': 18764.0, 'upper': 18840.9}


def solids(shape):
    ex, out = TopExp_Explorer(shape, TopAbs_SOLID), []
    while ex.More():
        out.append(TopoDS.Solid(ex.Current())); ex.Next()
    return out


def vol(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a, b); d.Perform(); return d.Value()


def read_step(p):
    r = STEPControl_Reader(); r.ReadFile(str(p)); r.TransferRoots(); return r.OneShape()


def moved(shape, trsf):
    return BRepBuilderAPI_Transform(shape, trsf, True).Shape()


def rot_y(angle):
    t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)), angle); return t


def reference_parts():
    sup = solids(read_step(REF/'supported_baseline_reference.step'))
    central = max(sup, key=lambda s: vol(s) if dist(s, BRepBuilderAPI_MakeEdge(gp_Pnt(0, -100, 0), gp_Pnt(0, 400, 0)).Edge()) < 1e-6 else -1)
    t = gp_Trsf(); t.SetTranslation(gp_Vec(0, -BASE_DROP, 0))
    base = moved(solids(read_step(REF/'base_reference.step'))[0], t)
    return central, base


def arm(blade, central, settings, y):
    psi = math.radians(float(twist_angle_deg(y/settings['height_mm'], settings))+DELTA_H)
    r = np.array([math.cos(psi), 0., math.sin(psi)]); t = np.array([-math.sin(psi), 0., math.cos(psi)])
    c0 = np.array([0., y, 0.])+D_T*t
    el = gp_Elips(gp_Ax2(gp_Pnt(*c0), gp_Dir(*r), gp_Dir(*t)), A_E, B_E)
    face = BRepBuilderAPI_MakeFace(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(el).Edge()).Wire()).Face()
    blank = BRepPrimAPI_MakePrism(face, gp_Vec(*(BLANK*r))).Shape()
    cut = BRepAlgoAPI_Cut(BRepAlgoAPI_Cut(blank, central).Shape(), blade).Shape()
    parts = [s for s in solids(cut) if vol(s) > 1.]
    hub = [s for s in parts if dist(s, central) < 1e-4 and dist(s, blade) < 1e-4]   # touches both: the real arm
    if len(hub) != 1:
        raise RuntimeError(f'expected one hub-and-blade-connected arm piece at y={y:.2f}, got {len(hub)} of {len(parts)}')
    a = hub[0]
    return a, {'y_mm': y, 'heading_deg': math.degrees(psi), 'volume_mm3': vol(a), 'gap_blade_mm': dist(a, blade),
               'gap_hub_mm': dist(a, central), 'overlap_blade_mm3': vol(BRepAlgoAPI_Common(a, blade).Shape()),
               'overlap_hub_mm3': vol(BRepAlgoAPI_Common(a, central).Shape())}


def write(shapes, path):
    comp, b = TopoDS_Compound(), BRep_Builder(); b.MakeCompound(comp)
    for s in shapes:
        b.Add(comp, s)
    w = STEPControl_Writer(); w.Transfer(comp, STEPControl_AsIs)
    if w.Write(str(path)) != IFSelect_RetDone:
        raise RuntimeError(f'STEP write failed {path}')


def build(name, params, central, base):
    out = OUT/name; out.mkdir(parents=True, exist_ok=True)
    design = {'schema_version': 1, 'name': name, 'height_mm': 410., 'top_global_angle_deg': 75.,
              'outer_radius_limit_mm': LIMIT, 'parameters': dict(params)}
    law = make_law(design)
    with tempfile.TemporaryDirectory() as tmp:
        blade, _ = build_solid(law, Path(tmp))
    n = int(params['blade_count'])
    arms, checks = [], []
    for label, y in (('lower', Y_L), ('upper', Y_L+300.)):
        a, c = arm(blade, central, law.settings, y)
        c['station'] = label; arms.append(a); checks.append(c)
    blades = [moved(blade, rot_y(2*math.pi*m/n)) for m in range(n)]
    all_arms = [moved(a, rot_y(2*math.pi*m/n)) for m in range(n) for a in arms]
    write([blade], out/f'{name}_blade.step')
    write(blades, out/f'{name}_rotor.step')
    write(blades+all_arms+[central, base], out/f'{name}_full.step')
    rep = {'design': design, 'blades': n, 'arms': 2*n, 'solids_in_full_model': n+2*n+2, 'arm_checks_blade0': checks,
           'blade_volume_mm3': vol(blade),
           'parts': {'blade': 'direct-G1 surface law', 'arms': 'MATHEMATICAL_MODEL.md section 7 equations, built here',
                     'shaft_hubs': 'verified supported baseline central body (unchanged copy)',
                     'base': 'native base part, verified assembly placement (195 mm drop)'},
           'scope': 'Geometry for viewing and later CFD/structural work. Arm contact and overlap checked on blade 0 '
                    '(copies are exact rotations). Not a SolidWorks feature tree; not a structural check.'}
    (out/'full_model.json').write_text(json.dumps(rep, indent=1)+'\n')
    return rep


def main():
    central, base = reference_parts()
    from aero import bo_screen as bo
    rows = {r['index']: r['params'] for r in bo.dataset()}
    designs = {'baseline': {'guide_radius_mm': 127.5, 'total_twist_deg': 123., 'twist_distribution': 0., 'chord_scale': 1.,
                            'thickness_ratio_multiplier': 1., 'blade_count': 3},
               'bo1004_power': rows[1004], 'bo1019_balanced': rows[1019], 's62_low_ripple': rows[62]}
    summary = {}
    for name, p in designs.items():
        rep = build(name, p, central, base)
        summary[name] = {c['station']: {k: round(c[k], 6) for k in ('volume_mm3', 'gap_blade_mm', 'gap_hub_mm',
                                                                      'overlap_blade_mm3', 'overlap_hub_mm3')}
                         for c in rep['arm_checks_blade0']}
        print(name, json.dumps(summary[name]), flush=True)
    b = summary['baseline']
    summary['baseline_vs_verified_solidworks_arm_volume_rel'] = {k: (b[k]['volume_mm3']-v)/v for k, v in REF_ARM_VOL.items()}
    (OUT/'full_model_summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    print(json.dumps(summary['baseline_vs_verified_solidworks_arm_volume_rel']))


if __name__ == '__main__':
    main()
