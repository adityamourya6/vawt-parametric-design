"""Detached 3D Fluent run driver: one case to settledness (amendment A, fluent3d/PREREGISTRATION_A.md).

Connects to a running Fluent solver (server mode), reads a prepared case, sets the rotor speed and time step,
initialises (or resumes from a saved data file), and runs one revolution at a time. After each revolution it
saves case+data, reads the torque report file, computes per-revolution mean Cp and stops when settled
(|mean(last 3) - mean(previous 3)| <= 0.01, checked from revolution 6) or at the cap.
Usage: python -m aero.fluent3d_campaign <server_folder> <case.cas.h5> <out_folder> <U> <R> <H> <TSR> <dphi_deg>
       [iters=15] [cap=15]
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

import ansys.fluent.core as pf

RHO = 1.225


def per_rev_cp(torque_file, steps_per_rev, omega, U, R, H):
    rows = [l.split() for l in Path(torque_file).read_text().splitlines() if l[:1].isdigit()]
    tq = np.array([float(r[1]) for r in rows])
    n = len(tq)//steps_per_rev
    area = 2*R*H
    return [float(tq[i*steps_per_rev:(i+1)*steps_per_rev].mean()*omega/(.5*RHO*area*U**3)) for i in range(n)]


def per_rev_ripple(torque_file, steps_per_rev, U, R, H):
    """Amendment A2 ripple per revolution: dCq = (Qmax - Qmin)/(0.5 rho U^2 2RH R)."""
    rows = [l.split() for l in Path(torque_file).read_text().splitlines() if l[:1].isdigit()]
    tq = np.array([float(r[1]) for r in rows])
    n = len(tq)//steps_per_rev
    return [float(np.ptp(tq[i*steps_per_rev:(i+1)*steps_per_rev])/(.5*RHO*U**2*2*R*H*R)) for i in range(n)]


LIVE_EVERY = 5                          # time steps between live frames (visualisation only; 10 deg per frame)


def live_setup(s, out, R, H, U, omega=0., chord=.1):
    """User request 2026-11-22: show the blades with their surface mesh instead of the default red domain box, then a
    live wind view (velocity on the mid-height plane, rotor-framed, colours 0..2U, with the blades) redrawn every
    LIVE_EVERY steps in the Fluent window and saved as frames. Best effort: any failure leaves the run untouched."""
    res, g = s.settings.results, s.settings.results.graphics
    blades = [w for w in s.settings.setup.boundary_conditions.wall.keys() if ':' in w.rsplit('-solid', 1)[-1]]
    (out/'frames').mkdir(exist_ok=True)
    try:
        g.picture.x_resolution, g.picture.y_resolution = 1600, 1000
        g.picture.use_window_resolution = False
    except Exception:
        pass
    try:                                # 1. blades with their surface mesh
        if 'live-mesh' not in g.mesh.keys():
            g.mesh.create(name='live-mesh')
        m = g.mesh['live-mesh']
        m.surfaces_list = blades
        try:
            m.options.edges, m.options.faces = True, True
        except Exception:
            pass
        m.display()
        s.settings.results.graphics.views.restore_view(view_name='isometric')
        s.settings.results.graphics.views.auto_scale()
        g.picture.save_picture(file_name=str(out/'frames'/'blades_mesh.png'))
    except Exception as e:
        print('LIVE mesh view failed:', type(e).__name__, str(e)[:200], flush=True)
    try:                                # 2. live wind slice, clipped to the rotor region
        ps = res.surfaces.plane_surface
        if 'live-mid' not in ps.keys():
            ps.create(name='live-mid')
        ps['live-mid'].method = 'point-and-normal'
        # slightly off mid-height so the cut does not pass exactly through a mesh node layer (dark sliver artefacts)
        ps['live-mid'].point, ps['live-mid'].normal = [0., H/2+SLICE_OFFSET, 0.], [0., 1., 0.]
        surf = 'live-mid'
        try:
            ic = res.surfaces.iso_clip
            for name, src, field, lo, hi in (('live-mid-x', 'live-mid', 'x-coordinate', -3*R, 8*R),
                                             ('live-mid-xz', 'live-mid-x', 'z-coordinate', -3*R, 3*R)):
                if name not in ic.keys():
                    ic.create(name=name)
                ic[name].set_state({'field': field, 'surfaces': [src], 'range': {'minimum': lo, 'maximum': hi}})
            surf = 'live-mid-xz'
        except Exception as e:
            print('LIVE clip failed, using full plane:', type(e).__name__, str(e)[:200], flush=True)
        c = g.contour
        if 'live-wind' not in c.keys():
            c.create(name='live-wind')
        c['live-wind'].field, c['live-wind'].surfaces_list = 'velocity-magnitude', [surf]+blades
        try:
            c['live-wind'].range_option.option = 'auto-range-off'
            c['live-wind'].range_option.auto_range_off.minimum = 0.
            c['live-wind'].range_option.auto_range_off.maximum = 2*U
        except Exception:
            pass
    except Exception as e:
        print('LIVE wind view failed:', type(e).__name__, str(e)[:200], flush=True)
        return False
    LIVE_EXTRA.clear()
    if VIDEO3:                          # user 2026-11-24: finalist videos from three sides (top, side along the wind, angle)
        try:
            ps = res.surfaces.plane_surface
            if 'live-side' not in ps.keys():
                ps.create(name='live-side')
            ps['live-side'].method = 'point-and-normal'
            ps['live-side'].point, ps['live-side'].normal = [0., H/2, SLICE_OFFSET], [0., 0., 1.]
            side = 'live-side'
            try:
                ic = res.surfaces.iso_clip
                for name, src, field, lo, hi in (('live-side-x', 'live-side', 'x-coordinate', -3*R, 8*R),
                                                 ('live-side-xy', 'live-side-x', 'y-coordinate', -.5*H, 1.5*H)):
                    if name not in ic.keys():
                        ic.create(name=name)
                    ic[name].set_state({'field': field, 'surfaces': [src], 'range': {'minimum': lo, 'maximum': hi}})
                side = 'live-side-xy'
            except Exception as e:
                print('LIVE side clip failed, using full plane:', type(e).__name__, str(e)[:200], flush=True)
            if 'live-wind-side' not in c.keys():
                c.create(name='live-wind-side')
            c['live-wind-side'].field, c['live-wind-side'].surfaces_list = 'velocity-magnitude', [side]+blades
            try:
                c['live-wind-side'].range_option.option = 'auto-range-off'
                c['live-wind-side'].range_option.auto_range_off.minimum = 0.
                c['live-wind-side'].range_option.auto_range_off.maximum = 2*U
            except Exception:
                pass
        except Exception as e:
            print('LIVE side view failed:', type(e).__name__, str(e)[:200], flush=True)
    try:                                # 3. user request: pressure on the blades, fixed range for the video
        if 'live-p' not in c.keys():
            c.create(name='live-p')
        c['live-p'].field, c['live-p'].surfaces_list = 'pressure', blades
        qw = .5*RHO*(omega*R+U)**2      # dynamic pressure at the fastest blade relative speed (TSR+1)U
        try:
            c['live-p'].range_option.option = 'auto-range-off'
            c['live-p'].range_option.auto_range_off.minimum = -2*qw
            c['live-p'].range_option.auto_range_off.maximum = qw
        except Exception:
            pass
        LIVE_EXTRA.append(('pressure', 'live-p', None))
    except Exception as e:
        print('LIVE pressure view failed:', type(e).__name__, str(e)[:200], flush=True)
    try:                                # 4. user request: vortices, same Q threshold as the end-of-run picture
        iso = res.surfaces.iso_surface
        if 'live-q' not in iso.keys():
            iso.create(name='live-q')
        iso['live-q'].field = 'q-criterion'
        qth = .5*(omega*R/chord)**2
        iso['live-q'].iso_values = [qth]
        if 'live-vort' not in c.keys():
            c.create(name='live-vort')
        c['live-vort'].field, c['live-vort'].surfaces_list = 'velocity-magnitude', ['live-q']+blades
        try:
            c['live-vort'].range_option.option = 'auto-range-off'
            c['live-vort'].range_option.auto_range_off.minimum = 0.
            c['live-vort'].range_option.auto_range_off.maximum = 2*U
        except Exception:
            pass
        LIVE_EXTRA.append(('vortex', 'live-vort', qth))
        print('LIVE extra views', [e[0] for e in LIVE_EXTRA], 'chord', chord, 'Q threshold', qth, flush=True)
    except Exception as e:
        print('LIVE vortex view failed:', type(e).__name__, str(e)[:200], flush=True)
    return True


LIVE_EXTRA = []                         # (frame prefix, contour name, Q threshold or None)
VIDEO3 = False                          # set by the 'video3' flag: three wind views, 60 frames per revolution
SLICE_OFFSET = 7e-4                     # m; visualisation only


def _lights(s, on):
    """Lighting off for the flat wind slice (flipped slivers were drawn dark grey), on for the 3D views."""
    try:
        s.settings.results.graphics.lights.lights_on = on
    except Exception:
        try:
            s.tui.display.set.lights.lights_on('yes' if on else 'no')
        except Exception:
            pass


def live_frame(s, out, step):
    g = s.settings.results.graphics
    winds = ([('wind_top', 'live-wind', 'top', None), ('wind_side', 'live-wind-side', 'front', None),
              ('wind_iso', 'live-wind', 'isometric', None)] if VIDEO3 else [('wind', 'live-wind', 'top', None)])
    for prefix, name, view, qth in winds + [(p, n, 'isometric', q) for p, n, q in LIVE_EXTRA]:
        try:
            if qth is not None:         # re-set the iso value so the vortex surface is recomputed from the new solution
                s.settings.results.surfaces.iso_surface['live-q'].iso_values = [qth]
            _lights(s, not prefix.startswith('wind'))
            g.contour[name].display()
            g.views.restore_view(view_name=view)
            g.views.auto_scale()
            g.picture.save_picture(file_name=str(out/'frames'/f'{prefix}_{step:05d}.png'))
        except Exception as e:
            print(f'LIVE {prefix} frame failed:', type(e).__name__, str(e)[:120], flush=True)


def design_chord(out):
    """Largest station chord of the design named in the run folder (runs/<name>_tsr...); Cheng rotor 0.10 m."""
    try:
        from aero.fluent3d_queue import dims
        return dims(Path(out).name.split('_tsr')[0])[2]
    except Exception:
        return .10


VIDEO_STEPS, VIDEO_EVERY = 180, 6        # end-of-run video pass: one full revolution at 2 deg steps, a frame every 12 deg (30 frames)
# (was 60, 4 = 120 deg; user 2026-11-22: too short, should cover the whole revolution)


def video_pass(s, out, R, H, U, omega, iters, step0=0):
    """User decision 2026-11-22: no drawing during the run (it more than doubled the time per revolution); instead, after
    the result is final, a short extra pass saves wind, pressure and vortex frames for three videos. Its torque goes to
    separate files and the saved case/data are not overwritten, so it cannot change the reported result."""
    rv = {}
    try:
        rfl = s.settings.solution.monitor.report_files
        rfl['torque-file'].file_name = str(out/'video_pass_torque.out')
        if 'torque-zones' in rfl.keys():
            rfl['torque-zones'].file_name = str(out/'video_pass_torque_zones.out')
        if not live_setup(s, out, R, H, U, omega, design_chord(out)):
            return {'video_pass': 'live setup failed'}
        t0, done = time.time(), 0
        while done < VIDEO_STEPS:
            s.settings.solution.run_calculation.dual_time_iterate(time_step_count=VIDEO_EVERY, max_iter_per_step=iters)
            done += VIDEO_EVERY
            live_frame(s, out, step0+done)      # frame number = real time step, so captions show the true revolution
        rv = {'video_pass': 'ok', 'video_pass_steps': done, 'video_pass_minutes': (time.time()-t0)/60}
    except Exception as e:
        rv = {'video_pass': f'failed: {type(e).__name__}: {str(e)[:200]}'}
    print(json.dumps(rv), flush=True)
    return rv


def main(server, case, out, U, R, H, tsr, dphi, iters=15, cap=15, full_iters=False, live=False, video=False):
    server, case, out = Path(server).resolve(), Path(case).resolve(), Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    s = pf.connect_to_fluent(server_info_file_name=str(server/'server_info.txt'))
    omega = tsr*U/R
    spr = int(round(360/dphi))
    status = out/'status.json'
    st = json.loads(status.read_text()) if status.exists() else {'revs_done': 0}
    resume = st['revs_done'] > 0 and (out/'latest.cas.h5').exists()
    s.settings.file.read_case_data(file_name=str(out/'latest.cas.h5')) if resume else s.settings.file.read_case(file_name=str(case))
    sol, setup = s.settings.solution, s.settings.setup
    fl = setup.cell_zone_conditions.fluid
    rotor = [z for z in fl.keys() if fl[z].mesh_motion.enable()][0]     # the zone made a sliding mesh by prepare
    setup.cell_zone_conditions.fluid[rotor].mesh_motion.mgrid_omega.value = omega
    sol.run_calculation.transient_controls.time_step_size = math.radians(dphi)/omega
    sol.run_calculation.transient_controls.max_iter_per_time_step = iters
    if full_iters:                      # amendment B: no residual stop, every step uses all `iters` iterations
        eqs = sol.monitor.residual.equations
        for e in list(eqs.keys()):
            eqs[e].check_convergence = False
        print('CONVERGENCE CHECK OFF', {e: eqs[e].check_convergence() for e in eqs.keys()}, flush=True)
    tfile = out/'torque.out'
    sol.monitor.report_files['torque-file'].file_name = str(tfile)
    try:                                # diagnostic: torque per blade wall zone, so a sign error can be traced
        rd, rfl = sol.report_definitions.moment, sol.monitor.report_files
        walls = [w for w in setup.boundary_conditions.wall.keys() if ':' in w.rsplit('-solid', 1)[-1]]
        names = []
        for i, w in enumerate(sorted(walls)):
            n = f'tq-zone-{i}'
            if n not in rd.keys():
                rd.create(name=n)
            rd[n].zones, rd[n].mom_axis, rd[n].mom_center, rd[n].report_output_type = [w], [0, 1, 0], [0., 0., 0.], 'Moment'
            names.append(n)
        if 'torque-zones' not in rfl.keys():
            rfl.create(name='torque-zones')
        rfl['torque-zones'].report_defs = names
        rfl['torque-zones'].file_name = str(out/'torque_zones.out')
        st['zone_reports'] = dict(zip(names, sorted(walls)))
        print('ZONE TORQUE REPORTS', len(names), flush=True)
    except Exception as e:
        st['zone_reports'] = f'not set up: {type(e).__name__}: {str(e)[:200]}'
    if not resume:
        sol.initialization.hybrid_initialize()
    cps = st.get('cp_per_rev', [])
    live = live and live_setup(s, out, R, H, U, omega, design_chord(out))
    while st['revs_done'] < cap:
        t0 = time.time()
        if live:                        # same total steps, split into chunks only to redraw the live view
            done = 0
            while done < spr:
                k = min(LIVE_EVERY, spr-done)
                sol.run_calculation.dual_time_iterate(time_step_count=k, max_iter_per_step=iters)
                done += k
                live_frame(s, out, st['revs_done']*spr+done)
        else:
            sol.run_calculation.dual_time_iterate(time_step_count=spr, max_iter_per_step=iters)
        st['revs_done'] += 1
        cps = per_rev_cp(tfile, spr, omega, U, R, H)
        for f in ('latest.cas.h5', 'latest.dat.h5'):
            (out/f).unlink(missing_ok=True)
        s.settings.file.write_case_data(file_name=str(out/'latest.cas.h5'))
        st.update(cp_per_rev=cps, ripple_dcq_per_rev=per_rev_ripple(tfile, spr, U, R, H), last_rev_hours=(time.time()-t0)/3600, omega=omega, dphi=dphi, iters=iters, tsr=tsr)
        if len(cps) >= 6:
            last3, prev3 = np.mean(cps[-3:]), np.mean(cps[-6:-3])
            st.update(cp_last3=float(last3), cp_prev3=float(prev3), change=float(last3-prev3))
            if abs(last3-prev3) <= .01:
                st['settled'] = True
                status.write_text(json.dumps(st, indent=1)+'\n')
                break
        st['settled'] = False
        status.write_text(json.dumps(st, indent=1)+'\n')
        print(json.dumps({k: st[k] for k in ('revs_done', 'cp_per_rev', 'last_rev_hours')}), flush=True)
    st['finished'] = True
    status.write_text(json.dumps(st, indent=1)+'\n')
    if video and not live:
        st.update(video_pass(s, out, R, H, U, omega, iters, st['revs_done']*spr))
        status.write_text(json.dumps(st, indent=1)+'\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    if 'video3' in a[11:]:
        VIDEO3, VIDEO_EVERY = True, 3   # 60 frames per revolution (every 6 deg)
    if 'videofull' in a[11:]:           # user 2026-11-24: full-simulation videos (all revolutions), five views, every 10 deg
        VIDEO3, LIVE_EVERY = True, 5
    main(a[0], a[1], a[2], *map(float, a[3:8]), iters=int(a[8]) if len(a) > 8 else 15, cap=int(a[9]) if len(a) > 9 else 15,
         full_iters=len(a) > 10 and a[10] == 'full', live='live' in a[11:] or 'videofull' in a[11:],
         video='video' in a[11:] or 'video3' in a[11:])
