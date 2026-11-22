"""Flow pictures from a saved 3D run (visualisation only; numbers are judged from torque, not pictures).

On a live Fluent solver session with graphics (started without -gu): read case+data, then save PNGs:
  1. velocity magnitude on the horizontal mid-height plane (top view);
  2. velocity magnitude on the vertical streamwise plane through the axis (side view);
  3. static pressure on the blade surfaces (isometric);
  4. vortex surfaces: Q-criterion iso-surface coloured by velocity (isometric). The Q threshold
     0.5*(omega*R/c)^2 is a visualisation choice, not a physical criterion.
Each picture is attempted independently; failures are recorded in pictures.json and never stop the queue.
Usage: python -m aero.fluent3d_pictures <server_folder> <case.cas.h5> <out_dir> <R> <H> <chord> <TSR> <U>
"""
import json
import sys
import traceback
import warnings
from pathlib import Path

import ansys.fluent.core as pf

warnings.filterwarnings('ignore')


def _save(s, png):
    png.unlink(missing_ok=True)
    try:
        s.settings.results.graphics.picture.save_picture(file_name=str(png))
    except Exception:
        s.tui.display.save_picture(f'"{png}"')
    if not png.exists():
        raise RuntimeError('picture file not written')


def _view(s, name):
    try:
        s.settings.results.graphics.views.restore_view(view_name=name)
    except Exception:
        s.tui.display.views.restore_view(name)
    try:
        s.settings.results.graphics.views.auto_scale()
    except Exception:
        pass


def main(server, case, out, R, H, chord, tsr, U):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    s = pf.connect_to_fluent(server_info_file_name=str(Path(server).resolve()/'server_info.txt'))
    s.settings.file.read_case_data(file_name=str(Path(case).resolve()))
    res, g = s.settings.results, s.settings.results.graphics
    try:
        pic = g.picture
        pic.x_resolution, pic.y_resolution = 1600, 1000
        pic.use_window_resolution = False
    except Exception:
        pass
    blades = [w for w in s.settings.setup.boundary_conditions.wall.keys() if ':' in w.rsplit('-solid', 1)[-1]]
    omega = tsr*U/R
    report = {'case': str(case), 'pictures': {}, 'q_threshold_1_s2': .5*(omega*R/chord)**2,
              'note': 'visualisation only; torque history is the quantitative result'}

    def attempt(name, fn):
        try:
            fn()
            report['pictures'][name] = 'ok'
        except Exception as e:
            report['pictures'][name] = f'failed: {type(e).__name__}: {str(e)[:300]}'
            traceback.print_exc()

    def plane(name, point, normal):
        ps = res.surfaces.plane_surface
        if name not in ps.keys():
            ps.create(name=name)
        p = ps[name]
        p.method = 'point-and-normal'
        p.point, p.normal = point, normal

    def contour(name, field, surfaces, view, png):
        c = g.contour
        if name not in c.keys():
            c.create(name=name)
        c[name].field = field
        c[name].surfaces_list = surfaces
        c[name].display()
        _view(s, view)
        _save(s, out/png)

    attempt('velocity_midheight_top', lambda: (plane('mid-height', [0., H/2, 0.], [0., 1., 0.]),
                                               contour('vel-mid', 'velocity-magnitude', ['mid-height'], 'top',
                                                       'velocity_midheight_top.png')))
    attempt('velocity_streamwise_side', lambda: (plane('streamwise', [0., H/2, 0.], [0., 0., 1.]),
                                                 contour('vel-side', 'velocity-magnitude', ['streamwise'], 'front',
                                                         'velocity_streamwise_side.png')))
    attempt('pressure_blades_iso', lambda: contour('p-blades', 'pressure', blades, 'isometric', 'pressure_blades_iso.png'))

    def vortices():
        iso = res.surfaces.iso_surface
        if 'q-vortex' not in iso.keys():
            iso.create(name='q-vortex')
        iso['q-vortex'].field = 'q-criterion'
        iso['q-vortex'].iso_values = [report['q_threshold_1_s2']]
        contour('q-vel', 'velocity-magnitude', ['q-vortex'], 'isometric', 'vortices_q_iso.png')
    attempt('vortices_q_iso', vortices)
    (out/'pictures.json').write_text(json.dumps(report, indent=1)+'\n')
    print('PICTURES', json.dumps(report['pictures']), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], a[2], *map(float, a[3:8]))
