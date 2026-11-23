"""Remake the three videos (wind, pressure, vortex) over one full revolution for runs that finished with the short
120-degree video pass or with wind only. Visualisation only: it reads each run's saved latest.cas.h5/latest.dat.h5,
runs one extra revolution with frames every 12 deg, and never overwrites the saved case/data or the result torque
files (the extra pass writes video_pass_torque*.out). Old frames and short videos are kept under frames_short/ and
*_short.mp4. Runs after the queue and the sign check (one Fluent session at a time).
Usage: python -m aero.fluent3d_rerender [wait] <run_name> [<run_name> ...]
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import ansys.fluent.core as pf
from aero.fluent3d_queue import D, ROOT, start_fluent, kill_fluent, _procs
from aero.fluent3d_campaign import video_pass

SERVER = D/'rerender'


def dims_for(run):
    from aero.fluent3d_queue import dims
    d = dims(run.split('_tsr')[0])
    return d[0], d[1]


def one(s, run):
    out = D/'runs'/run
    st = json.loads((out/'status.json').read_text())
    if not st.get('finished'):
        return {run: 'not finished, skipped'}
    if (out/'frames').exists():
        old = out/'frames_short'
        if old.exists():
            shutil.rmtree(out/'frames')          # an earlier rerender attempt; frames_short already holds the originals
        else:
            (out/'frames').rename(old)
    for p in ('wind', 'pressure', 'vortex'):
        m = out/f'{p}_movie.mp4'
        if m.exists() and not (out/f'{p}_movie_short.mp4').exists():
            m.rename(out/f'{p}_movie_short.mp4')
    R, H = dims_for(run)
    s.settings.file.read_case_data(file_name=str(out/'latest.cas.h5'))
    U = s.settings.setup.boundary_conditions.velocity_inlet[
        list(s.settings.setup.boundary_conditions.velocity_inlet.keys())[0]].momentum.velocity_magnitude.value()
    spr = int(round(360/st.get('dphi', 2.)))
    rv = video_pass(s, out, R, H, U, st['omega'], st.get('iters', 15), st['revs_done']*spr)
    with open(out/'video.log', 'a') as f:
        rc = subprocess.run([sys.executable, '-m', 'aero.fluent3d_video', str(out/'frames'), str(out/'wind_movie.mp4'), '5'],
                            cwd=ROOT, stdout=f, stderr=subprocess.STDOUT).returncode
    rv['movies'] = {p: (out/f'{p}_movie.mp4').exists() for p in ('wind', 'pressure', 'vortex')}
    rv['video_rc'] = rc
    return {run: rv}


def main(runs, wait=False):
    SERVER.mkdir(parents=True, exist_ok=True)
    if wait:
        while not (D/'geometry/sign_check.done').exists() or _procs('cx2610.exe'):
            time.sleep(60)
    rep = {}
    for run in runs:
        start_fluent(SERVER, gpu=True)
        try:
            s = pf.connect_to_fluent(server_info_file_name=str(SERVER/'server_info.txt'))
            rep.update(one(s, run))
        except Exception as e:
            rep[run] = f'failed: {type(e).__name__}: {str(e)[:300]}'
        finally:
            kill_fluent(SERVER)
        print(json.dumps({run: rep[run]}), flush=True)
        (SERVER/'result.json').write_text(json.dumps(rep, indent=1)+'\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    main([r for r in a if r != 'wait'], wait='wait' in a)
