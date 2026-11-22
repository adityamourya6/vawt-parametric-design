"""Scripted solver-side preparation of a 3D sliding-mesh case (the steps first done by hand on the Cheng case).

On a live Fluent solver session: read the mesh, delete the blade-interior cell zones, split the outer box into its
six planes and type them (inlet at min x, outlet at max x, symmetry elsewhere), turn the rotor/stator wall pairs into
an interior, make the rotor a rotating frame and convert it to a sliding mesh (Fluent creates the interfaces), set
physics (transient 2nd order, SST k-omega, inlet speed, 1% turbulence), the torque monitor about +y on the blades,
and write the case.
Usage: python -m aero.fluent3d_prepare <server_folder> <mesh.msh.h5> <case_out.cas.h5> <U> <R> <TSR>
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

import ansys.fluent.core as pf
from ansys.fluent.core import SurfaceDataType, SurfaceFieldDataRequest


def prepare(s, mesh, case_out, U, R, tsr):
    s.settings.file.read_case(file_name=str(mesh))
    st = s.settings.setup
    cz, bc = st.cell_zone_conditions, st.boundary_conditions
    fluids = list(cz.fluid.keys())
    blades = [z for z in fluids if ':' in z.rsplit('-solid', 1)[-1]]
    for z in blades:
        s.tui.mesh.modify_zones.delete_cell_zone(z)
    fluids = list(cz.fluid.keys())
    assert len(fluids) == 2, fluids
    walls = list(bc.wall.keys())
    # rotor = the fluid zone whose name prefixes the blade walls (e.g. "<rotor>-<rotor>:1_4")
    rotor = max(fluids, key=lambda f: sum(w.startswith(f+'-'+f) for w in walls))
    stator = [f for f in fluids if f != rotor][0]
    box = [w for w in walls if w.startswith(stator+':')]
    assert len(box) == 1, box
    s.tui.mesh.modify_zones.sep_face_zone_angle(box[0], 45, 'yes')
    planes = [w for w in bc.wall.keys() if w.startswith(box[0])]
    fd = s.fields.field_data
    ext = {}
    for z in planes:
        v = np.asarray(fd.get_field_data(SurfaceFieldDataRequest(surfaces=[z], data_types=[SurfaceDataType.Vertices]))[z].vertices).reshape(-1, 3)
        ext[z] = (v.min(0), v.max(0))
    xmin = min(e[0][0] for e in ext.values()); xmax = max(e[1][0] for e in ext.values())
    inlet = [z for z, (lo, hi) in ext.items() if abs(hi[0]-lo[0]) < 1e-6 and abs(lo[0]-xmin) < 1e-6]
    outlet = [z for z, (lo, hi) in ext.items() if abs(hi[0]-lo[0]) < 1e-6 and abs(lo[0]-xmax) < 1e-6]
    sym = [z for z in planes if z not in inlet+outlet]
    assert len(inlet) == 1 and len(outlet) == 1 and len(sym) == 4, (inlet, outlet, sym)
    bc.set_zone_type(zone_list=inlet, new_type='velocity-inlet')
    bc.set_zone_type(zone_list=outlet, new_type='pressure-outlet')
    bc.set_zone_type(zone_list=sym, new_type='symmetry')
    pairs = [w for w in bc.wall.keys() if rotor in w and stator in w and not w.endswith('-shadow')]
    bc.set_zone_type(zone_list=pairs, new_type='interior')
    omega = tsr*U/R
    rf = cz.fluid[rotor].reference_frame
    rf.frame_motion = True
    rf.reference_frame_axis_direction = [0, 1, 0]
    rf.mrf_omega.value = omega
    s.tui.mesh.modify_zones.mrf_to_sliding_mesh(rotor)
    mi = st.mesh_interfaces.interface.get_state() or {}
    if not mi:                                           # recreate if Fluent did not keep them
        ifs = list(bc.interface.keys())
        for i, b in enumerate(sorted(z for z in ifs if not z.endswith('-shadow'))):
            st.mesh_interfaces.create(si_name=f'rotor-stator-{i+1}', zone1_list=[b], zone2_list=[b+'-shadow'])
        mi = st.mesh_interfaces.interface.get_state()
    areas = sorted(round(float(v['area'][0]), 4) for v in mi.values())
    st.general.solver.time = 'unsteady-2nd-order'
    st.models.viscous.model = 'k-omega'
    st.models.viscous.k_omega_model = 'sst'
    vi = bc.velocity_inlet[inlet[0]]
    vi.momentum.velocity_magnitude.value = U
    vi.turbulence.turbulent_intensity = .01
    sol = s.settings.solution
    sol.methods.p_v_coupling.flow_scheme = 'Coupled'
    blade_walls = [w for w in bc.wall.keys()]
    rd = sol.report_definitions.moment
    if 'torque' not in rd.keys():
        rd.create(name='torque')
    t = rd['torque']
    t.zones = blade_walls
    t.mom_axis = [0, 1, 0]
    t.mom_center = [0., 0., 0.]
    t.report_output_type = 'Moment'
    rfl = sol.monitor.report_files
    if 'torque-file' not in rfl.keys():
        rfl.create(name='torque-file')
    rfl['torque-file'].report_defs = ['torque']
    Path(case_out).unlink(missing_ok=True)
    s.settings.file.write_case(file_name=str(case_out))
    info = {'rotor': rotor, 'stator': stator, 'deleted_blade_zones': len(blades), 'inlet': inlet, 'outlet': outlet,
            'symmetry': len(sym), 'interface_areas_m2': areas, 'blade_walls': len(blade_walls), 'omega': omega}
    print('PREPARED', json.dumps(info), flush=True)
    return info


if __name__ == '__main__':
    a = sys.argv[1:]
    s = pf.connect_to_fluent(server_info_file_name=str(Path(a[0]).resolve()/'server_info.txt'))
    prepare(s, Path(a[1]).resolve(), Path(a[2]).resolve(), float(a[3]), float(a[4]), float(a[5]))
