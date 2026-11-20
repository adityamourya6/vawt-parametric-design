"""Polars for the recovered helical-blade horizontal sections (XFOIL + documented 360-degree extension).

Preregistration: output/profile_polars/20261120/PREREGISTRATION.md
"""
import json
import math
from pathlib import Path

import numpy as np

SOURCE = Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json')
OUTPUT = Path('output/profile_polars/20261120')
XFOIL = Path.home()/'AppData/Local/vawt-tools/xfoil-6.99/xfoil.exe'


def section(station, source=SOURCE):
    """Unit-chord contour of a station (LE (0,0), TE (1,0), counterclockwise)."""
    data = json.loads(Path(source).read_text())
    st = data['stations'][station]
    return np.array(st['shape']['coordinates'], float), st


def describe(xy):
    """Thickness, camber, their chordwise locations and TE wedge angle from a unit-chord contour."""
    le = int(np.argmin(xy[:, 0]))
    a, b = xy[:le+1], xy[le:]
    xs = np.linspace(.005, .995, 199)
    ya = np.interp(xs, a[::-1, 0], a[::-1, 1]) if a[0, 0] > a[-1, 0] else np.interp(xs, a[:, 0], a[:, 1])
    yb = np.interp(xs, b[:, 0], b[:, 1]) if b[-1, 0] > b[0, 0] else np.interp(xs, b[::-1, 0], b[::-1, 1])
    upper, lower = np.maximum(ya, yb), np.minimum(ya, yb)
    t, c = upper-lower, (upper+lower)/2
    i, j = int(np.argmax(t)), int(np.argmax(np.abs(c)))
    k = np.searchsorted(xs, .95)
    te_angle = math.degrees(math.atan2(t[k], 1-xs[k]))
    return {'t_over_c': float(t[i]), 'x_t': float(xs[i]), 'camber': float(c[j]), 'x_camber': float(xs[j]),
            'te_wedge_deg_from_95pct': te_angle, 'points': len(xy)}


def camber_line(xy, n=99):
    le = int(np.argmin(xy[:, 0]))
    a, b = xy[:le+1][::-1], xy[le:]
    xs = np.linspace(.02, .98, n)
    ya = np.interp(xs, a[:, 0], a[:, 1]) if np.all(np.diff(a[:, 0]) > 0) else np.interp(xs, *zip(*sorted(map(tuple, a))))
    yb = np.interp(xs, b[:, 0], b[:, 1]) if np.all(np.diff(b[:, 0]) > 0) else np.interp(xs, *zip(*sorted(map(tuple, b))))
    return xs, (ya+yb)/2


def conformity(station, source=SOURCE):
    """Fit a circle to the global camber line and compare it with the rotation circle about the axis."""
    xy, st = section(station, source)
    le, te = np.array(st['leading_edge_m'])[[0, 2]], np.array(st['trailing_edge_m'])[[0, 2]]
    c = st['shape']['chord_m']
    ec = (te-le)/np.linalg.norm(te-le)
    n3 = np.array(st['strip_frame']['normal'])[[0, 2]]
    en = n3-ec*(n3@ec); en /= np.linalg.norm(en)
    xs, yc = camber_line(xy)
    pts = le+np.outer(xs*c, ec)+np.outer(yc*c, en)
    # Algebraic circle fit.
    A = np.column_stack([2*pts[:, 0], 2*pts[:, 1], np.ones(len(pts))])
    sol, *_ = np.linalg.lstsq(A, (pts**2).sum(1), rcond=None)
    centre = sol[:2]; rho = math.sqrt(sol[2]+centre@centre)
    resid = np.abs(np.linalg.norm(pts-centre, axis=1)-rho).max()
    radii = np.linalg.norm(pts, axis=1)
    te_check = np.linalg.norm(le+c*ec-te)
    return {'station': station, 'camber_circle_radius_m': rho, 'camber_circle_centre_offset_from_axis_m': float(np.linalg.norm(centre)),
            'camber_circle_fit_max_residual_m': float(resid), 'camber_line_radius_min_m': float(radii.min()),
            'camber_line_radius_max_m': float(radii.max()), 'chord_m': c, 'te_reconstruction_error_m': float(te_check)}


def xfoil_sweep(xy, reynolds, folder, alpha_end, step=.5, ncrit=9., panels=200, iterations=150, timeout=300):
    """One XFOIL session sweeping from 0 deg to alpha_end; returns converged rows (alpha, cl, cd, cm)."""
    import subprocess
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    (folder/'foil.dat').write_text('section\n'+''.join(f'{x:.8f} {y:.8f}\n' for x, y in xy))
    (folder/'polar.txt').unlink(missing_ok=True)
    step = abs(step) if alpha_end > 0 else -abs(step)
    cmds = (f'PLOP\nG\n\nLOAD foil.dat\nPPAR\nN {panels}\n\n\nPANE\nOPER\nVISC {reynolds:.6g}\nVPAR\nN {ncrit}\n\n'
            f'ITER {iterations}\nPACC\npolar.txt\n\nASEQ 0 {alpha_end} {step}\nPACC\n\nQUIT\n')
    (folder/'commands.in').write_text(cmds)
    try:
        p = subprocess.run([str(XFOIL)], input=cmds, cwd=folder, text=True, capture_output=True, timeout=timeout,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        (folder/'xfoil.log').write_text(p.stdout)
    except subprocess.TimeoutExpired:
        (folder/'xfoil.log').write_text('TIMEOUT')
    rows = []
    if (folder/'polar.txt').exists():
        ready = False
        for line in (folder/'polar.txt').read_text().splitlines():
            if line.strip().startswith('------'):
                ready = True; continue
            if ready:
                v = line.split()
                if len(v) >= 5:
                    rows.append({'alpha': float(v[0]), 'cl': float(v[1]), 'cd': float(v[2]), 'cm': float(v[4])})
    return rows


def plot_sections(stations=(0, 8, 16), out=OUTPUT/'sections.png'):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 3))
    ref = 5*.21*(.2969*np.sqrt(np.linspace(0, 1, 200))-.126*np.linspace(0, 1, 200)-.3516*np.linspace(0, 1, 200)**2
                 + .2843*np.linspace(0, 1, 200)**3-.1015*np.linspace(0, 1, 200)**4)
    ax.plot(np.linspace(0, 1, 200), ref, ':', color='0.5', label='NACA 0021 (stand-in)')
    ax.plot(np.linspace(0, 1, 200), -ref, ':', color='0.5')
    for s in stations:
        xy, st = section(s)
        d = describe(xy)
        ax.plot(xy[:, 0], xy[:, 1], label=f"station {s} (h={st['height_m']:.3f} m): t/c {d['t_over_c']:.3f}, camber {d['camber']:+.3f}")
    ax.set_aspect('equal'); ax.grid(alpha=.3); ax.legend(fontsize=7, loc='lower right')
    ax.set_title('Recovered horizontal sections of doe1105base (unit chord, LE at 0)', fontsize=9)
    fig.tight_layout(); fig.savefig(out, dpi=140); plt.close(fig)


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['describe']:
        for s in range(17):
            print(s, {k: round(v, 4) if isinstance(v, float) else v for k, v in describe(section(s)[0]).items()})
        plot_sections()
