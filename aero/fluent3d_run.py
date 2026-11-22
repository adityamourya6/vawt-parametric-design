"""Finish the 3D case on a live Fluent session: inlet turbulence, torque monitor about +y on the blades,
transient controls, initialisation, save, and run N time steps.
Usage: python -m aero.fluent3d_run <server_folder> <U> <R> <TSR> <steps> <tag> [iters_per_step] [no_init]
"""
import json
import math
import sys
import time
from pathlib import Path

import ansys.fluent.core as pf


def main(folder, U, R, tsr, steps, tag, iters=20, init=True):
    folder = Path(folder).resolve()
    s = pf.connect_to_fluent(server_info_file_name=str(folder/'server_info.txt'))
    st, sol = s.settings.setup, s.settings.solution
    bc = st.boundary_conditions
    vi = bc.velocity_inlet[list(bc.velocity_inlet.keys())[0]]
    vi.turbulence.turbulent_intensity = .01
    walls = list(bc.wall.keys())
    t = sol.report_definitions.moment['torque']
    t.zones = walls
    t.mom_axis = [0, 1, 0]
    t.mom_center = [0., 0., 0.]
    t.report_output_type = 'Moment'
    rf = sol.monitor.report_files
    if 'torque-file' not in rf.keys():
        rf.create(name='torque-file')
    rf['torque-file'].report_defs = ['torque']
    rf['torque-file'].file_name = str(folder/f'torque_{tag}.out')
    omega = tsr*U/R
    tc = sol.run_calculation.transient_controls
    tc.time_step_size = math.radians(1.)/omega
    tc.max_iter_per_time_step = iters
    print('TORQUE', json.dumps(t.get_state(), default=str)[:600], flush=True)
    if init:
        sol.initialization.hybrid_initialize()
        case = folder/f'cheng_{tag}.cas.h5'
        case.unlink(missing_ok=True)
        s.settings.file.write_case(file_name=str(case))
    t0 = time.time()
    sol.run_calculation.dual_time_iterate(time_step_count=steps, max_iter_per_step=iters)
    dt = time.time()-t0
    print(json.dumps({'steps': steps, 'wall_s': dt, 's_per_step': dt/steps,
                      'est_hours_per_revolution': dt/steps*360/3600}), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], float(a[1]), float(a[2]), float(a[3]), int(a[4]), a[5], int(a[6]) if len(a) > 6 else 20,
         init=not (len(a) > 7 and a[7] == 'no_init'))
