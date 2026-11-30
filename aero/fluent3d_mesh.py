"""3D sliding-mesh volume mesh in Fluent Meshing (watertight workflow), driven by PyFluent 0.44.

Preregistration: output/rotor_validation/20261121/fluent3d/PREREGISTRATION.md
Fluent Meshing must be started separately in server mode (relaunch before every run: initialising a second
watertight workflow in one session crashes Fluent 2026 R1). Lengths in the workflow are millimetres.
Usage: python -m aero.fluent3d_mesh <folder with server_info.txt> <domain.step> <R_m> <H_m> <chord_m> <blade_size_mm> <out.msh.h5>
"""
import json
import time
import sys
from pathlib import Path

import ansys.fluent.core as pf


def classify(mu, R, H, chord, only=None):
    """Boundary type per face zone from its bounding box (domain of aero/rotor3d_geometry.build_domain, in mm)."""
    R, H, c = R*1e3, H*1e3, chord*1e3
    rc, y0, y1 = 1.5*R, -c, H+c
    tol = 1e-3*max(R, H)
    out = {}
    for z in mu.get_face_zones(filter='*'):
        name = mu.convert_zone_ids_to_name_strings(zone_id_list=[z])[0]
        if only is not None and z not in only:
            continue
        (x0, ya, z0), (x1, yb, z1) = mu.get_bounding_box_of_zone_list(zone_id_list=[z])
        flat = lambda a, b: abs(a-b) < tol
        if flat(x0, x1) and flat(x0, -10*R):
            kind = 'velocity-inlet'
        elif flat(x0, x1) and flat(x0, 20*R):
            kind = 'pressure-outlet'
        elif (flat(z0, z1) and abs(abs(z0)-10*R) < tol) or (flat(ya, yb) and (flat(ya, -3*H) or flat(ya, 4*H))):
            kind = 'symmetry'
        elif max(abs(x0), abs(x1), abs(z0), abs(z1)) > rc-tol and max(abs(x0), abs(x1), abs(z0), abs(z1)) < rc+tol \
                and ya > y0-tol and yb < y1+tol:
            kind = 'interface'          # cylinder side or caps (they span the full radius)
        else:
            kind = 'wall'               # blade surfaces, end caps, blunt trailing edges
        out[name] = {'id': z, 'type': kind, 'bbox_mm': [[x0, ya, z0], [x1, yb, z1]]}
    return out


def setargs(task, values):
    for k, v in values.items():
        getattr(task, k).set_state(v)


def main(folder, step, R, H, chord, blade_size, out_mesh, n_layers=5, max_size=None, interface_size=None, te_size=.5, sharp=False, min_size=None, first_height=None, growth=1.2, share_gap=None, share_rel=.02):
    folder, step, out_mesh = Path(folder).resolve(), Path(step).resolve(), Path(out_mesh).resolve()
    m = pf.connect_to_fluent(server_info_file_name=str(folder/'server_info.txt'))
    wt = m.watertight()
    wt.import_geometry.file_name.set_state(str(step))
    wt.import_geometry.length_unit.set_state('mm')
    wt.import_geometry.import_cad_preferences.separate_zone_by.set_state('face')
    wt.import_geometry()
    mu = m.meshing_utilities
    zones = classify(mu, R, H, chord)
    walls = [n for n, z in zones.items() if z['type'] == 'wall']
    iface = [n for n, z in zones.items() if z['type'] == 'interface']
    counts = {k: sum(1 for z in zones.values() if z['type'] == k) for k in
              ('velocity-inlet', 'pressure-outlet', 'symmetry', 'interface', 'wall')}
    print('ZONES', json.dumps(counts), flush=True)
    assert counts['velocity-inlet'] == 1 and counts['pressure-outlet'] == 1 and counts['symmetry'] == 4 \
        and counts['interface'] in (3, 6), counts
    # Local sizing on the blades and the interface cylinder. The narrow blunt trailing edges (about 0.5 mm) are
    # resolved by the global proximity size function (min size te_size*0.8, 1 cell per gap).
    # Trailing-edge strips: each blade has 2 flat end caps (y constant) and 2 curved faces (main surface, TE strip);
    # the TE strip is the curved face with far fewer CAD facets. Pair curved faces by blade via their bounding boxes.
    curved = [n for n in walls if abs(zones[n]['bbox_mm'][0][1]-zones[n]['bbox_mm'][1][1]) > 1.]
    nfac = {n: mu.get_face_zone_count(face_zone_id_list=[zones[n]['id']]) for n in curved}
    n_blades = len(walls)//4
    te = [] if sharp else sorted(curved, key=lambda n: nfac[n])[:n_blades]
    print('TE strips (facets):', {n: nfac[n] for n in te}, 'main surfaces:', sorted(nfac[n] for n in curved if n not in te), flush=True)
    rest = [n for n in walls if n not in te]
    ls = wt.add_local_sizing_wtm
    controls = ([('trailing-edges', te, te_size)] if te else [])+[('blades', rest, blade_size),
                                                                  ('interface', iface, interface_size or 4*blade_size)]
    for cname, faces, size in controls:
        setargs(ls, {'add_child': 'yes', 'boi_control_name': cname, 'boi_execution': 'Face Size',
                     'boi_zoneor_label': 'zone', 'boi_size': size, 'boi_growth_rate': 1.2})
        lst = next(a for a in ('boi_face_zone_list', 'boi_zone_list', 'boi_face_label_list') if hasattr(ls, a))
        print('SIZING list attribute:', lst, flush=True)
        getattr(ls, lst).set_state(faces)
        ls.add_child_and_update()
    sm = wt.create_surface_mesh
    sm.cfd_surface_mesh_controls.min_size.set_state(min_size or te_size*.8)
    sm.cfd_surface_mesh_controls.max_size.set_state(max_size or 2.5e3*R)
    sm.cfd_surface_mesh_controls.growth_rate.set_state(growth)        # global (far-field) growth
    sm()
    dg = wt.describe_geometry
    dg.setup_type.set_state('fluid')
    if hasattr(dg, 'capping_required'):
        dg.capping_required.set_state(False)
    dg()
    # Zones are renamed by the surface mesher: classify again by location under the current names.
    mesh_objs = [o for o in mu.get_all_objects() if not o.startswith('origin-')]   # mesh objects, not imported CAD
    mesh_zone_ids = set()
    for o in mesh_objs:
        mesh_zone_ids |= set(mu.get_face_zones_of_object(object_name=o) or [])
    print('MESH OBJECTS', mesh_objs, len(mesh_zone_ids), 'zones', flush=True)
    zones = classify(mu, R, H, chord, only=mesh_zone_ids)
    counts = {k: sum(1 for z in zones.values() if z['type'] == k) for k in
              ('velocity-inlet', 'pressure-outlet', 'symmetry', 'interface', 'wall')}
    print('ZONES after surface mesh', json.dumps(counts), flush=True)
    st = getattr(wt, 'apply_share_topology', None)  # runs inside update_boundaries: configure it before that
    if st is not None:
        print('ST defaults', str(st.arguments())[:2500], flush=True)
        if share_gap is not None:                     # 2026-11-29: the defaults (0.75 mm gap, 0.1 x local size join
            st.gap_distance.set_state(share_gap)      # tolerance) join the two halves of a sharp blade near its tip
            st.share_topology_preferences.relative_share_topology_tolerance.set_state(share_rel)
            print('ST set', str(st.arguments())[:2500], flush=True)
    ub = wt.update_boundaries
    print('UB defaults', str(ub.arguments())[:1500], flush=True)
    setargs(ub, {'selection_type': 'zone', 'boundary_zone_list': list(zones),
                 'boundary_zone_type_list': [z['type'] for z in zones.values()]})
    ub()
    # Regions: the blade interiors are closed volumes that must not be meshed (type 'dead').
    ur = wt.update_regions
    print('UR defaults', str(ur.arguments())[:1500], flush=True)
    objs = mu.get_all_objects()
    print('OBJECTS', objs, flush=True)
    objs = [o for o in mu.get_all_objects() if not o.startswith('origin-')]
    obj, names = next(((o, r) for o in objs for r in [mu.get_regions(object_name=o)] if r), (None, []))
    print('REGION OBJECT', obj, flush=True)
    vol = {n: mu.get_region_volume(object_name=obj, region_name=n)[0] for n in names}
    keep = sorted(names, key=vol.get)[-2:]            # stator box and rotor air; the rest are blade interiors
    types = ['fluid' if n in keep else 'dead' for n in names]
    print('REGION VOLUMES mm3', {n: round(vol[n]) for n in names}, flush=True)
    # Guard (2026-11-29, PC A N2_ripple 7 mm): a wrong face join can merge the blade voids into the rotor air.
    # Fluent then meshes the blade interiors as fluid and can crash while writing. Refuse such a mesh here.
    rotor_air = sorted(vol.values())[-2] if len(vol) >= 2 else 0.
    voids = sorted(vol.values())[:-2]
    big_voids = [v for v in voids if v > 1e4]         # ignore slivers from the join; count real blade voids
    # blade count from the domain metadata written next to the STEP (face counting fails for ruled lofts)
    meta = step.with_suffix('.json')
    n_blades_expected = json.loads(meta.read_text()).get('blades') if meta.exists() else None
    if n_blades_expected is None:                     # no metadata: identical blades must give near-equal voids
        n_blades_expected = len(big_voids) if big_voids and max(big_voids) < 1.05*min(big_voids) else -1
    cyl_guess = 3.14159*(1.5*R*1e3)**2*(H*1e3)        # lower bound on rotor-air volume (mm3): the rotor cylinder is larger
    print('REGION CHECK rotor_air', round(rotor_air), 'blade voids', [round(v) for v in big_voids],
          'expected blades', n_blades_expected, flush=True)
    if rotor_air < .5*cyl_guess or len(big_voids) != n_blades_expected:
        raise RuntimeError(f'region check failed: rotor air {rotor_air:.0f} mm3, blade voids {len(big_voids)} '
                           f'(expected {n_blades_expected}); the surface mesh joined faces it should not have')
    print('REGIONS', dict(zip(names, types)), flush=True)
    if names:
        setargs(ur, {'region_name_list': names, 'region_type_list': types})
    ur()
    bl = wt.add_boundary_layers
    if first_height:                                  # amendment B: set wall-function first height directly
        setargs(bl, {'add_child': 'yes', 'control_name': 'blade-layers', 'offset_method_type': 'uniform',
                     'number_of_layers': n_layers, 'first_height': first_height, 'rate': 1.2})
    else:
        setargs(bl, {'add_child': 'yes', 'control_name': 'blade-layers', 'offset_method_type': 'smooth-transition',
                     'number_of_layers': n_layers, 'transition_ratio': .272, 'rate': 1.2})
    bl.add_child_and_update()
    vm = wt.create_volume_mesh_wtm
    vm.volume_fill.set_state('poly-hexcore')
    vm()
    out_mesh.parent.mkdir(parents=True, exist_ok=True)
    out_mesh.unlink(missing_ok=True)                 # an existing file triggers an unanswered overwrite prompt
    m.tui.file.write_mesh(f'"{out_mesh}"')        # quoted: the project path contains spaces
    if not out_mesh.exists():
        raise RuntimeError('mesh file was not written')
    last, same = -1, 0                               # HDF5 is written in pieces: wait until the size stops changing
    for _ in range(120):
        n = out_mesh.stat().st_size
        same = same+1 if n == last and n > 0 else 0
        if same >= 3:
            break
        last = n
        time.sleep(5)
    print('MESH BYTES', out_mesh.stat().st_size, flush=True)
    (out_mesh.parent/(out_mesh.name+'.zones.json')).write_text(json.dumps(zones, indent=1)+'\n')
    mu.get_all_objects()                              # raises if Fluent crashed while writing (seen on PC A: c0000374)
    print('WROTE', out_mesh, flush=True)
    (out_mesh.parent/(out_mesh.name+'.ok')).write_text(json.dumps({'bytes': out_mesh.stat().st_size})+chr(10))
    try:                                              # close Fluent cleanly so the HDF5 file is closed, not killed mid-write
        m.exit()
    except Exception as e:
        print('EXIT', type(e).__name__, e, flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    kw = dict(x.split('=') for x in a[7:] if '=' in x)
    main(a[0], a[1], float(a[2]), float(a[3]), float(a[4]), float(a[5]), a[6], sharp='sharp' in a[7:],
         interface_size=float(kw['interface']) if 'interface' in kw else None,
         max_size=float(kw['max']) if 'max' in kw else None, n_layers=int(kw.get('layers', 5)),
         min_size=float(kw['min']) if 'min' in kw else None,
         first_height=float(kw['fh']) if 'fh' in kw else None, growth=float(kw.get('growth', 1.2)),
         share_gap=float(kw['gap']) if 'gap' in kw else None,
         share_rel=float(kw.get('rel', .02)))
