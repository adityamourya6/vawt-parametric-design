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


def _view(s, name, zoom=None):
    try:
        s.settings.results.graphics.views.restore_view(view_name=name)
    except Exception:
        s.tui.display.views.restore_view(name)
    try:
        s.settings.results.graphics.views.auto_scale()
    except Exception:
        pass
    if zoom:                            # frame the rotor instead of the whole far-field box
        try:
            s.settings.results.graphics.views.camera.zoom(factor=zoom)
        except Exception:
            try:
                s.tui.display.views.camera.zoom_camera(zoom)
            except Exception:
                pass


def _range(obj, lo, hi):
    """Fixed colour range so the wind is not washed out by the tip-speed maximum. Best effort."""
    try:
        obj.range_option.option = 'auto-range-off'
        obj.range_option.auto_range_off.minimum = lo
        obj.range_option.auto_range_off.maximum = hi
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

    # --- user request 2026-11-22: rotor-framed, colourful wind together with the colourful blades -----------------
    def overlays(on):
        try:
            s.tui.display.set.overlays('yes' if on else 'no')
        except Exception:
            pass

    def clip(src, name, field, lo, hi):
        ic = res.surfaces.iso_clip
        try:
            if name not in ic.keys():
                ic.create(name=name)
            ic[name].set_state({'field': field, 'surfaces': [src], 'range': {'minimum': lo, 'maximum': hi}})
        except Exception:
            s.tui.surface.iso_clip(field, src, name, lo, hi)
        return name

    def framed_plane(base, name, f2):
        """Plane clipped to x in [-3R, 8R] and the second coordinate in +/-3R (+H for y), so auto-scale frames the rotor."""
        a = clip(base, name+'-x', 'x-coordinate', -3*R, 8*R)
        lo, hi = (-3*R, 3*R) if f2 == 'z-coordinate' else (-H, 2*H)
        return clip(a, name, f2, lo, hi)

    def fancy_contour(name, field, surfaces, view, png, lo=None, hi=None):
        c = g.contour
        if name not in c.keys():
            c.create(name=name)
        c[name].field, c[name].surfaces_list = field, surfaces
        if lo is not None:
            _range(c[name], lo, hi)
        c[name].display()
        return c[name]

    vmax = 2*U                           # wind colours 0..2U: freestream mid-scale, wake blue, speed-up red
    attempt('wind_top_rotor_zoom', lambda: (overlays(False),
            fancy_contour('vel-mid-zoom', 'velocity-magnitude', [framed_plane('mid-height', 'mid-zoom', 'z-coordinate')],
                          'top', None, 0., vmax), _view(s, 'top'), _save(s, out/'wind_top_rotor_zoom.png')))
    attempt('wind_side_rotor_zoom', lambda: (overlays(False),
            fancy_contour('vel-side-zoom', 'velocity-magnitude', [framed_plane('streamwise', 'side-zoom', 'y-coordinate')],
                          'front', None, 0., vmax), _view(s, 'front'), _save(s, out/'wind_side_rotor_zoom.png')))

    def rotor_and_wind():
        overlays(False)
        fancy_contour('p-blades', 'pressure', blades, 'isometric', None).display()
        overlays(True)
        fancy_contour('vel-mid-zoom', 'velocity-magnitude', ['mid-zoom'], 'isometric', None, 0., vmax)
        _view(s, 'isometric')
        _save(s, out/'rotor_and_wind_iso.png')
        overlays(False)
    attempt('rotor_and_wind_iso', rotor_and_wind)

    def streamlines():
        ls = res.surfaces.line_surface
        if 'release-line' not in ls.keys():
            try:
                ls.create(name='release-line')
                ls['release-line'].set_state({'p0': {'x': -3*R, 'y': H/2, 'z': -1.5*R}, 'p1': {'x': -3*R, 'y': H/2, 'z': 1.5*R}})
            except Exception:
                s.tui.surface.line_surface('release-line', -3*R, H/2, -1.5*R, -3*R, H/2, 1.5*R)
        pl = g.pathline
        if 'wind-paths' not in pl.keys():
            pl.create(name='wind-paths')
        p = pl['wind-paths']
        p.field, p.release_from_surfaces = 'velocity-magnitude', ['release-line']
        _range(p, 0., vmax)
        overlays(False)
        fancy_contour('p-blades', 'pressure', blades, 'isometric', None).display()
        overlays(True)
        p.display()
        _view(s, 'isometric')
        _save(s, out/'wind_streamlines_iso.png')
        overlays(False)
    attempt('wind_streamlines_iso', streamlines)
    (out/'pictures.json').write_text(json.dumps(report, indent=1)+'\n')
    print('PICTURES', json.dumps(report['pictures']), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], a[2], *map(float, a[3:8]))
