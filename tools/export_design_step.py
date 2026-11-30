"""Export screen/BO designs as CAD STEP files for viewing in SolidWorks.

Each design is built with the same direct-G1 surface law the screen uses (helical_direct_surface.build_solid):
one exact blade solid, then N copies turned about the shaft (Y axis). Blades only: no shaft, hubs or arms.
Writes output/cad_exports/20261123/<name>/<name>_blade.step and <name>_rotor.step.
Usage: python tools/export_design_step.py
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aero.geometry import make_law                    # noqa: E402
from helical_direct_surface import build_solid         # noqa: E402

OUT = ROOT/'output/cad_exports/20261123'
LIMIT = json.loads((ROOT/'designs/approved_parameter_bounds.json').read_text())['outer_radius_limit_mm']
BASE = {'guide_radius_mm': 127.5, 'total_twist_deg': 123., 'twist_distribution': 0., 'chord_scale': 1.,
        'thickness_ratio_multiplier': 1., 'blade_count': 3}


def screen_params(index):
    sys.path.insert(0, str(ROOT))
    from aero import bo_screen as bo
    return next(r['params'] for r in bo.dataset() if r['index'] == index)


def export(name, params):
    from OCP.BRep import BRep_Builder
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Trsf
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
    from OCP.TopoDS import TopoDS_Compound
    out = OUT/name
    out.mkdir(parents=True, exist_ok=True)
    design = {'schema_version': 1, 'name': name, 'height_mm': 410., 'top_global_angle_deg': 75.,
              'outer_radius_limit_mm': LIMIT, 'parameters': dict(params)}
    solid, _ = build_solid(make_law(design), out)          # writes equation_blade.step (one blade, mm)
    (out/'equation_blade.step').replace(out/f'{name}_blade.step')
    comp, b = TopoDS_Compound(), BRep_Builder()
    b.MakeCompound(comp)
    n = int(params['blade_count'])
    for m in range(n):
        t = gp_Trsf()
        t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)), 2*math.pi*m/n)
        b.Add(comp, BRepBuilderAPI_Transform(solid, t, True).Shape())
    w = STEPControl_Writer()
    w.Transfer(comp, STEPControl_AsIs)
    if w.Write(str(out/f'{name}_rotor.step')) != IFSelect_RetDone:
        raise RuntimeError('rotor STEP export failed')
    (out/'design.json').write_text(json.dumps(design, indent=1)+'\n')
    return out


def main():
    designs = {'baseline': BASE, 'bo1004_power': screen_params(1004), 'bo1019_balanced': screen_params(1019),
               's62_low_ripple': screen_params(62)}
    for name, p in designs.items():
        print(name, export(name, p), flush=True)


if __name__ == '__main__':
    main()
