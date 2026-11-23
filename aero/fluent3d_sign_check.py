"""Torque-sign and imported-geometry check on the Cheng case (fluent3d/geometry/PREREGISTRATION_SIGN.md).

Runs after the queue has finished (waits for queue.done and for no Fluent session), on the GPU solver:
 1. Leading-edge direction read from the blade mesh Fluent actually imported: at mid-height, per blade, the end of the
    section with the thicker profile 25 % in from it is the leading edge; it must face the motion direction
    v = omega y x r (positive omega about +y).
 2. Spin in still air: inlet speed 0, same omega and time step as the TSR 1.46 run, one revolution. A rotor spinning
    in still air can only be braked, so the reported M_y * omega must be negative. Positive means a flipped sign.
Usage: python -m aero.fluent3d_sign_check [wait]
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

import ansys.fluent.core as pf
from aero.fluent3d_queue import D, start_fluent, kill_fluent, _procs

OUT = D/'geometry/sign_check'
CASE = D/'solve_cheng_B/cheng_B6_tsr1.46.cas.h5'
R, H, U, TSR, DPHI = .21, .54, 9.12, 1.46, 2.


def blade_le_check(s, blades):
    from ansys.fluent.core import SurfaceFieldDataRequest, SurfaceDataType
    d = s.fields.field_data.get_field_data(SurfaceFieldDataRequest(surfaces=blades, data_types=[SurfaceDataType.Vertices]))
    pts = []
    for b in blades:
        v = d[b]
        v = getattr(v, 'vertices', None) if not isinstance(v, (dict, np.ndarray)) else (v['vertices'] if isinstance(v, dict) else v)
        pts.append(np.asarray(v, float).reshape(-1, 3))
    p = np.vstack(pts)
    ymid = .5*(p[:, 1].min()+p[:, 1].max())
    band = p[np.abs(p[:, 1]-ymid) < .01*(p[:, 1].max()-p[:, 1].min())]
    az = np.degrees(np.arctan2(band[:, 2], band[:, 0])) % 360
    order = np.argsort(az)
    gaps = np.diff(np.r_[az[order], az[order][0]+360])
    cuts = np.sort(np.where(gaps > 20)[0])
    groups, start = [], cuts[-1]+1
    for c in cuts:
        idx = np.r_[order[start:], order[:c+1]] if start > c else order[start:c+1]
        groups.append(idx)
        start = c+1
    res = []
    for g in groups:
        q = band[g][:, [0, 2]]
        c = q.mean(0)
        rh = c/np.linalg.norm(c)
        t = np.array([c[1], -c[0]])/np.linalg.norm(c)      # (x, z) part of y x r: motion direction for +omega
        sc, n = q@t, q@rh
        f = (sc-sc.min())/(sc.max()-sc.min())
        th = lambda a: float(np.ptp(n[np.abs(f-a) < .04])) if np.any(np.abs(f-a) < .04) else float('nan')
        t_plus, t_minus = th(.75), th(.25)
        res.append({'azimuth_deg': float(np.degrees(np.arctan2(c[1], c[0])) % 360), 'nodes': int(len(g)),
                    'thickness_near_motion_end_m': t_plus, 'thickness_near_trailing_end_m': t_minus,
                    'leading_edge_faces_motion': bool(t_plus > t_minus)})
    return {'mid_height_y_m': float(ymid), 'blades_found': len(res), 'blades': res,
            'all_leading_edges_face_motion': bool(res) and all(r['leading_edge_faces_motion'] for r in res)}


def main(wait=False):
    OUT.mkdir(parents=True, exist_ok=True)
    if wait:
        while not (D/'queue.done').exists() or _procs('cx2610.exe'):
            time.sleep(60)
    rep = {'started': time.strftime('%Y-%m-%d %H:%M:%S'), 'case': str(CASE)}
    start_fluent(OUT, gpu=True)
    try:
        s = pf.connect_to_fluent(server_info_file_name=str(OUT/'server_info.txt'))
        s.settings.file.read_case(file_name=str(CASE))
        st, sol = s.settings.setup, s.settings.solution
        blades = [w for w in st.boundary_conditions.wall.keys() if ':' in w.rsplit('-solid', 1)[-1]]
        try:
            rep['geometry'] = blade_le_check(s, blades)
        except Exception as e:
            rep['geometry'] = f'failed: {type(e).__name__}: {str(e)[:300]}'
        print(json.dumps(rep, indent=1), flush=True)
        fl = st.cell_zone_conditions.fluid
        rotor = [z for z in fl.keys() if fl[z].mesh_motion.enable()][0]
        omega = TSR*U/R
        fl[rotor].mesh_motion.mgrid_omega.value = omega
        inlet = list(st.boundary_conditions.velocity_inlet.keys())[0]
        st.boundary_conditions.velocity_inlet[inlet].momentum.velocity_magnitude.value = 0.
        sol.run_calculation.transient_controls.time_step_size = math.radians(DPHI)/omega
        tfile = OUT/'still_air_torque.out'
        tfile.unlink(missing_ok=True)
        sol.monitor.report_files['torque-file'].file_name = str(tfile)
        sol.initialization.hybrid_initialize()
        spr = int(round(360/DPHI))
        sol.run_calculation.dual_time_iterate(time_step_count=spr, max_iter_per_step=15)
        tq = np.array([float(l.split()[1]) for l in tfile.read_text().splitlines() if l[:1].isdigit()])
        half = tq[len(tq)//2:]
        rep['still_air'] = {'omega_rad_s': omega, 'inlet_speed_m_s': 0., 'steps': int(len(tq)),
                            'mean_My_second_half_Nm': float(half.mean()), 'power_W': float(half.mean()*omega),
                            'sign_correct (power < 0)': bool(half.mean()*omega < 0)}
    except Exception as e:
        rep['error'] = f'{type(e).__name__}: {str(e)[:300]}'
    finally:
        kill_fluent(OUT)
    rep['finished'] = time.strftime('%Y-%m-%d %H:%M:%S')
    (OUT/'result.json').write_text(json.dumps(rep, indent=1)+'\n')
    print(json.dumps(rep, indent=1), flush=True)


if __name__ == '__main__':
    main(wait='wait' in sys.argv[1:])
