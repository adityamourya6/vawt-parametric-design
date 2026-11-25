"""Amendment F: why is Fluent 0.22 low on Cheng's rotor? (output/rotor_validation/20261125/fluent_cheng_fix/PREREGISTRATION.md)

F1: blade y+ on the settled mesh-B GPU state.
F2: from that state, 2 revolutions at 1 degree per step and 30 iterations per step (residual stop off).
Usage: python -m aero.fluent3d_cheng_fix
"""
import json
import math
import shutil
from pathlib import Path

import ansys.fluent.core as pf

from aero import fluent3d_queue as fq
from aero.fluent3d_campaign import per_rev_cp

D = fq.D
FOLDER = D/'solve_cheng_B'
SRC = D/'runs/chengB6_tsr1.46_gpu'
OUT = Path('output/rotor_validation/20261125/fluent_cheng_fix').resolve()
U, R, H, TSR = 9.12, .21, .54, 1.46
DPHI, ITERS, REVS = 1., 30, 2
MEASURED, BASE = .105, -.117


def f1():
    f = OUT/'yplus_meshB.json'
    if not f.exists():
        fq.py('aero.fluent3d_diag', str(FOLDER), str(f), str(SRC/'latest.cas.h5'), logfile=OUT/'f1.log')
    return json.loads(f.read_text()) if f.exists() else None


def f2():
    out = OUT/'f2_1deg_30it'
    out.mkdir(parents=True, exist_ok=True)
    st_file = out/'status.json'
    st = json.loads(st_file.read_text()) if st_file.exists() else {}
    if st.get('finished'):
        return st
    start = out/'start.cas.h5'
    for ext in ('cas', 'dat'):                      # a private copy of the settled state; the original is never touched
        dst = out/f'start.{ext}.h5'
        if not dst.exists():
            shutil.copy2(SRC/f'latest.{ext}.h5', dst)
    s = pf.connect_to_fluent(server_info_file_name=str(FOLDER/'server_info.txt'))
    s.settings.file.read_case_data(file_name=str(start))
    sol = s.settings.solution
    omega = TSR*U/R
    sol.run_calculation.transient_controls.time_step_size = math.radians(DPHI)/omega
    sol.run_calculation.transient_controls.max_iter_per_time_step = ITERS
    eqs = sol.monitor.residual.equations
    for e in list(eqs.keys()):
        eqs[e].check_convergence = False
    tfile = out/'torque.out'
    tfile.unlink(missing_ok=True)
    sol.monitor.report_files['torque-file'].file_name = str(tfile)
    spr = int(round(360/DPHI))
    cps = []
    for rev in range(REVS):
        sol.run_calculation.dual_time_iterate(time_step_count=spr, max_iter_per_step=ITERS)
        cps = per_rev_cp(tfile, spr, omega, U, R, H)
        st = {'dphi': DPHI, 'iters': ITERS, 'revs_done': rev+1, 'cp_per_rev': cps}
        st_file.write_text(json.dumps(st, indent=1)+'\n')
        print(json.dumps(st), flush=True)
    s.settings.file.write_case_data(file_name=str(out/'final.cas.h5'))
    cp = cps[-1]
    st.update(finished=True, cp_f2=cp, change_vs_2deg=cp-BASE, error_vs_measured=cp-MEASURED,
              numerics_major_cause=abs(cp-BASE) >= .04, passes_gate=abs(cp-MEASURED) <= .04)
    st_file.write_text(json.dumps(st, indent=1)+'\n')
    return st


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fq.start_fluent(FOLDER, gpu=True)
    try:
        y = f1()
        fq.log(cheng_fix_f1=(y or {}).get('blades', 'failed'))
        fq.kill_fluent(FOLDER)                     # fresh session for the solve (diag leaves data loaded)
        fq.start_fluent(FOLDER, gpu=True)
        r = f2()
        fq.log(cheng_fix_f2=r)
    finally:
        fq.kill_fluent(FOLDER)
    (OUT/'RESULT.json').write_text(json.dumps({'f1_yplus_meshB': (y or {}).get('blades'), 'f2': r}, indent=1)+'\n')
    print(json.dumps({'f1': (y or {}).get('blades'), 'f2': r}), flush=True)


if __name__ == '__main__':
    main()
