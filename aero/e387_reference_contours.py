"""Explicit interpolants of NASA Table I; no new measured data are implied."""
import csv
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from aero.su2_backend import binary_hash

REFERENCE = Path('references/aero/e387_nasa_tm4062')


def reconstruct(kind, samples=801, parameter_power=1.):
    if kind not in ['design', 'measured']:
        raise ValueError('Choose design or measured Table I ordinates')
    if type(samples) is not int or samples < 101:
        raise ValueError('At least 101 samples required')
    if parameter_power not in [1., .5]:
        raise ValueError('Supported parameter powers: chord-distance 1 or centripetal .5')
    manifest = json.loads((REFERENCE/'geometry_source.json').read_text())
    if binary_hash(REFERENCE/manifest['csv']) != manifest['csv_sha256']:
        raise ValueError('Reference table identity changed')
    with (REFERENCE/manifest['csv']).open() as stream:
        rows = list(csv.DictReader(stream))
    sides = [np.array([[float(r['x_over_c']), float(r[f'z_{kind}_over_c'])]
                       for r in rows if r['surface'] == side]) for side in ['upper', 'lower']]
    # Upper TE -> LE -> lower TE, excluding the duplicated LE table entry.
    knots = np.vstack([sides[0][::-1], sides[1][1:]])
    intervals = np.linalg.norm(np.diff(knots, axis=0), axis=1)**parameter_power
    parameter = np.r_[0., np.cumsum(intervals)]; parameter /= parameter[-1]
    curve = PchipInterpolator(parameter, knots, axis=0)
    t = np.unique(np.r_[np.linspace(0, 1, samples), parameter])
    body = curve(t)
    # Preserve printed knot coordinates byte-for-value; interpolator roundoff
    # at an endpoint must not invent a different finite trailing edge.
    body[np.searchsorted(t, parameter)] = knots
    closed = np.vstack([body, body[0]])
    area = .5*np.sum(closed[:-1, 0]*closed[1:, 1]-closed[1:, 0]*closed[:-1, 1])
    le = np.searchsorted(t, parameter[len(sides[0])-1])
    upper, lower = body[:le+1][::-1], body[le:]
    if not np.all(np.isfinite(closed)) or area <= 0 or np.any(np.linalg.norm(np.diff(closed, axis=0), axis=1) <= 0):
        raise ValueError('Invalid closed contour')
    if np.any(np.diff(upper[:, 0]) <= 0) or np.any(np.diff(lower[:, 0]) <= 0):
        raise ValueError('Section branches are not strictly ordered in X')
    # Union of both branches' vertex X values checks every breakpoint of the
    # exported piecewise-linear thickness function; only the shared LE is zero.
    grid = np.unique(np.r_[upper[1:, 0], lower[1:, 0], np.linspace(.00001, 1., 2001)])
    thickness = np.interp(grid, upper[:, 0], upper[:, 1])-np.interp(grid, lower[:, 0], lower[:, 1])
    if np.any(thickness <= 0):
        raise ValueError('Upper/lower branches cross')
    report = {'ordinate_choice': kind, 'parameter_power': parameter_power,
              'interpolator': 'componentwise PCHIP along cumulative powered chord distance',
              'unique_table_knots': len(knots), 'closed_export_points': len(closed),
              'max_table_knot_error': float(np.max(np.abs(curve(parameter)-knots))),
              'nominal_chord': 1., 'reference_origin_xy': [0., 0.],
              'nominal_quarter_chord_xy': [.25, 0.],
              'trailing_edge_gap': float(body[0, 1]-body[-1, 1]),
              'enclosed_area': float(area), 'sampled_maximum_vertical_thickness': float(thickness.max()),
              'reference_csv_sha256': manifest['csv_sha256'],
              'geometry_screen_passed': True, 'cfd_mesh_accepted': False,
              'aerodynamic_validated': False,
              'scope': 'Explicit interpolant through printed coordinates; cap is a straight closure. Finite table precision, continuous-shape uncertainty and spanwise manufacturing variation remain.'}
    return closed, report


def campaign(destination):
    root = Path(destination); root.mkdir(parents=True, exist_ok=False)
    reports = {}
    for kind in ['design', 'measured']:
        for power, label in [(1., 'distance'), (.5, 'centripetal')]:
            points, report = reconstruct(kind, parameter_power=power)
            name = f'{kind}_{label}'
            path = root/f'{name}.csv'
            with path.open('w', newline='\n') as stream:
                np.savetxt(stream, points, delimiter=',', header='x_over_c,z_over_c', comments='', fmt='%.16g')
            report['export_sha256'] = binary_hash(path)
            reports[name] = report
    (root/'contours.json').write_text(json.dumps(reports, indent=2)+'\n')
    return reports


if __name__ == '__main__':
    import sys
    print(json.dumps(campaign(sys.argv[1]), indent=2))
