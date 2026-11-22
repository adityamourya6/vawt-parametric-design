"""3D sliding-mesh Fluent solver set-up and run (preregistration: output/rotor_validation/20261121/fluent3d/PREREGISTRATION.md).

Fluent (solver mode) must be started separately in server mode; this script connects with PyFluent 0.44.
Geometry convention (aero/rotor3d_geometry.py): flow along +x, rotation axis +y, blades travel toward +theta
(z toward x), i.e. positive rotation about +y.
Usage:
  python -m aero.fluent3d_solve <server_folder> <mesh> <case_out_folder> <U> <R> <H> <TSR> <steps> [iters_per_step]
"""
import json
import math
import sys
from pathlib import Path

import ansys.fluent.core as pf

RHO = 1.225


def show(obj, label):
    try:
        print(label, json.dumps(obj.get_state(), default=str)[:3000], flush=True)
    except Exception as e:
        print(label, 'ERR', e, flush=True)


def setup(s, mesh, U, R, H, tsr, dphi_deg=1.):
    s.settings.file.read_case(file_name=str(mesh))
    s.settings.mesh.check()
    bc = s.settings.setup.boundary_conditions
    iface = list(bc.interface.keys())
    rotor_side = [n for n in iface if '1.1-solid' in n]
    stator_side = [n for n in iface if '1.2-solid' in n]
    print('INTERFACES rotor', rotor_side, 'stator', stator_side, flush=True)
    s.settings.setup.mesh_interfaces.create(si_name='rotor-stator', zone1_list=rotor_side, zone2_list=stator_side)
    zones = list(s.settings.setup.cell_zone_conditions.fluid.keys())
    print('CELL ZONES', zones, flush=True)
    # The rotor cell zone is the one adjacent to the blade walls.
    walls = list(bc.wall.keys())
    s.settings.setup.general.solver.time = 'unsteady-2nd-order'
    vis = s.settings.setup.models.viscous
    vis.model = 'k-omega'
    vis.k_omega_model = 'sst'
    omega = tsr*U/R
    return {'omega': omega, 'dt': math.radians(dphi_deg)/omega, 'walls': walls, 'zones': zones,
            'rotor_side': rotor_side, 'stator_side': stator_side}


if __name__ == '__main__':
    a = sys.argv[1:]
    folder, mesh = Path(a[0]).resolve(), Path(a[1]).resolve()
    s = pf.connect_to_fluent(server_info_file_name=str(folder/'server_info.txt'))
    info = setup(s, mesh, *map(float, a[3:7]))
    print(json.dumps(info, indent=1, default=str))
    for z in info['zones']:
        show(s.settings.setup.cell_zone_conditions.fluid[z], f'ZONE {z}')
    show(s.settings.setup.boundary_conditions.velocity_inlet[list(s.settings.setup.boundary_conditions.velocity_inlet.keys())[0]], 'INLET')
