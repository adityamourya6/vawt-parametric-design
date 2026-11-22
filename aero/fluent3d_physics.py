"""Physics, numerics, torque monitor and run for the 3D sliding-mesh case (on a live Fluent session).

Preregistration: output/rotor_validation/20261121/fluent3d/PREREGISTRATION.md (SST k-omega with wall functions,
transient 2nd order, 1 deg per step, Cp averaged over the last 3 revolutions).
Usage: python -m aero.fluent3d_physics <server_folder> <U> <R> <H> <TSR> <steps> [iters_per_step]
"""
import json
import math
import sys
from pathlib import Path

import ansys.fluent.core as pf


def step(label, fn):
    try:
        fn()
        print('OK', label, flush=True)
    except Exception as e:
        print('FAIL', label, type(e).__name__, str(e)[:300], flush=True)
        raise


def configure(s, U, R, H, tsr, iters=20, dphi_deg=1.):
    st = s.settings.setup
    bc = st.boundary_conditions
    walls = list(bc.wall.keys())
    inlet = list(bc.velocity_inlet.keys())[0]
    outlet = list(bc.pressure_outlet.keys())[0]
    omega = tsr*U/R
    dt = math.radians(dphi_deg)/omega
    step('transient 2nd order', lambda: setattr(st.general.solver, 'time', 'unsteady-2nd-order'))
    step('k-omega', lambda: setattr(st.models.viscous, 'model', 'k-omega'))
    step('sst', lambda: setattr(st.models.viscous, 'k_omega_model', 'sst'))
    vi = bc.velocity_inlet[inlet]
    step('inlet speed', lambda: setattr(vi.momentum.velocity_magnitude, 'value', U))
    print('INLET STATE', json.dumps(vi.get_state(), default=str)[:1200], flush=True)
    step('rotor speed', lambda: setattr(
        st.cell_zone_conditions.fluid[[z for z in st.cell_zone_conditions.fluid.keys() if '1.1-solid' in z][0]]
        .mesh_motion.mgrid_omega, 'value', omega))
    sol = s.settings.solution
    step('coupled', lambda: setattr(sol.methods.p_v_coupling, 'flow_scheme', 'Coupled'))
    rd = sol.report_definitions.moment
    step('torque report', lambda: rd.create(name='torque'))
    print('TORQUE DEF', json.dumps(rd['torque'].get_state(), default=str)[:1200], flush=True)
    return {'omega': omega, 'dt': dt, 'walls': walls, 'inlet': inlet, 'outlet': outlet}


if __name__ == '__main__':
    a = sys.argv[1:]
    s = pf.connect_to_fluent(server_info_file_name=str(Path(a[0]).resolve()/'server_info.txt'))
    info = configure(s, float(a[1]), float(a[2]), float(a[3]), float(a[4]))
    print(json.dumps({k: v for k, v in info.items() if k != 'walls'}, indent=1))
