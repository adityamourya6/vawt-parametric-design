"""GPU-vs-CPU speed and agreement test (fluent3d/PREREGISTRATION_D_gpu.md).

On a live Fluent session (CPU solver, or native GPU solver started with -gpu), read the saved Cheng case+data,
apply the same run settings as aero/fluent3d_campaign.py (rotor speed, 2 deg step, 15 iterations, no residual stop),
run N time steps, and record wall time per step and the torque history. Nothing in the source run is overwritten.
Usage: python -m aero.fluent3d_gpu_bench <server_folder> <case.cas.h5> <out.json> <U> <R> <H> <TSR> <dphi> <steps> <label>
"""
import json
import math
import sys
import time
import traceback
from pathlib import Path

import ansys.fluent.core as pf


def main(server, case, out_json, U, R, H, tsr, dphi, steps, label):
    out_json = Path(out_json).resolve(); out_json.parent.mkdir(parents=True, exist_ok=True)
    rep = {'label': label, 'case': str(case), 'steps': steps, 'ok': False}
    try:
        s = pf.connect_to_fluent(server_info_file_name=str(Path(server).resolve()/'server_info.txt'))
        t0 = time.time()
        s.settings.file.read_case_data(file_name=str(Path(case).resolve()))
        rep['read_s'] = time.time()-t0
        sol, setup = s.settings.solution, s.settings.setup
        fl = setup.cell_zone_conditions.fluid
        rotor = [z for z in fl.keys() if fl[z].mesh_motion.enable()][0]
        omega = tsr*U/R
        for k, getter in (('mesh_motion_as_saved', lambda: fl[rotor].mesh_motion.get_state()),
                          ('torque_report', lambda: sol.report_definitions.moment['torque'].get_state())):
            try:                        # sign check: rotation axis/direction and torque axis (diagnostic only)
                rep[k] = getter()
            except Exception as e:
                rep[k] = f'unreadable: {e}'
        fl[rotor].mesh_motion.mgrid_omega.value = omega
        sol.run_calculation.transient_controls.time_step_size = math.radians(dphi)/omega
        sol.run_calculation.transient_controls.max_iter_per_time_step = 15
        eqs = sol.monitor.residual.equations
        for e in list(eqs.keys()):
            eqs[e].check_convergence = False
        tfile = out_json.with_name(f'torque_{label}.out')
        tfile.unlink(missing_ok=True)
        sol.monitor.report_files['torque-file'].file_name = str(tfile)
        t0 = time.time()
        sol.run_calculation.dual_time_iterate(time_step_count=int(steps), max_iter_per_step=15)
        wall = time.time()-t0
        rows = [l.split() for l in tfile.read_text().splitlines() if l[:1].isdigit()]
        rep.update(ok=True, wall_s=wall, s_per_step=wall/steps, torque=[float(r[1]) for r in rows], omega=omega)
    except Exception as e:
        rep['error'] = f'{type(e).__name__}: {str(e)[:500]}'
        traceback.print_exc()
    out_json.write_text(json.dumps(rep, indent=1)+'\n')
    print('BENCH', json.dumps({k: rep.get(k) for k in ('label', 'ok', 's_per_step', 'error')}), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], a[2], *map(float, a[3:8]), int(a[8]), a[9])
