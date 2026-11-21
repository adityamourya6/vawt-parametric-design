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


def global_contour(station, source=SOURCE):
    """Section contour in global (x, z) metres, as exported (TE first)."""
    xy, st = section(station, source)
    le, te = np.array(st['leading_edge_m'])[[0, 2]], np.array(st['trailing_edge_m'])[[0, 2]]
    c = st['shape']['chord_m']
    ec = (te-le)/np.linalg.norm(te-le)
    n3 = np.array(st['strip_frame']['normal'])[[0, 2]]
    en = n3-ec*(n3@ec); en /= np.linalg.norm(en)
    return le+np.outer(xy[:, 0]*c, ec)+np.outer(xy[:, 1]*c, en), st


def unwrap(station, r0=None, source=SOURCE):
    """Conformal map of the circular-path section to rectilinear flow.

    (r, phi) -> (X, Y) = (r0 * phi, r0 * ln(r / r0)), phi = atan2(x, z) (approved travel direction), so the
    circle r = r0 becomes the straight line Y = 0 and travel becomes +X. This is the standard
    curvilinear-to-rectilinear transformation used for flow-curvature ("virtual camber") analysis.
    Returns the unit-chord equivalent foil (TE first, LE at origin, chord on +x... see below) and placement:
    twist_le_out_deg (chord angle in the mapped plane, LE above TE in Y = LE outward), and the
    radius of the mapped quarter chord.
    """
    g, st = global_contour(station, source)
    out = unwrap_contour(g, r0)
    out.update({'height_m': st['height_m'], 'horizontal_chord_m': st['shape']['chord_m']})
    return out


def unwrap_contour(g, r0=None):
    """Core of `unwrap` for any global contour g = [(x, z)], TE first, travel direction +atan2(x, z)."""
    g = np.asarray(g, float)
    if np.allclose(g[0], g[-1]):
        g = g[:-1]
    r = np.hypot(g[:, 0], g[:, 1])
    phi = np.unwrap(np.arctan2(g[:, 0], g[:, 1]))
    if r0 is None:
        r0 = float(np.mean(r))
    X, Y = r0*(phi-phi[0]), r0*np.log(r/r0)
    P = np.column_stack([X, Y])
    te = P[0]
    li = int(np.argmax(np.linalg.norm(P-te, axis=1)))
    le = P[li]
    chord = float(np.linalg.norm(le-te))
    d = (te-le)/chord                                  # LE -> TE, points along -X (travel is +X)
    twist = math.degrees(math.atan2(le[1]-te[1], abs(le[0]-te[0])))  # LE higher Y = LE outward
    # Local foil frame: x along LE->TE; +y = rotate(d, +90 deg) which, with d ~ -X, points to -Y,
    # i.e. toward the rotation axis. QBlade's non-inverted foil has its +y (suction at +alpha) side
    # facing the axis (inferred from the verified twist/AoA sign probes), so this frame matches.
    n = np.array([-d[1], d[0]])
    if n[1] > 0:
        raise ValueError('Unexpected chord orientation in mapped plane')
    local = np.column_stack([(P-le)@d, (P-le)@n])/chord
    # XFOIL order: TE -> upper (+y) -> LE -> lower -> TE.
    if local[1:li, 1].mean() < local[li+1:, 1].mean():
        local = np.vstack([local[:1], local[1:][::-1]])
    local = np.vstack([local, local[:1]])  # close at the TE for XFOIL
    qc_mapped = le+.25*chord*d
    qc_radius = float(r0*math.exp(qc_mapped[1]/r0))
    qc_lead = float(math.degrees(phi[0]+qc_mapped[0]/r0))   # travel-direction azimuth of the mapped QC
    return {'foil': local, 'chord_m': chord, 'twist_le_out_deg': twist, 'r0_m': r0,
            'qc_radius_m': qc_radius, 'qc_lead_deg': qc_lead}


def xfoil_sweep(xy, reynolds, folder, alpha_end, step=.5, ncrit=9., panels=200, iterations=150, timeout=300,
                alpha_start=0.):
    """One XFOIL session sweeping from alpha_start to alpha_end; returns converged rows (alpha, cl, cd, cm)."""
    import subprocess
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    foil = 'section\n'+''.join(f'{x:.8f} {y:.8f}\n' for x, y in xy)
    step = abs(step) if alpha_end > 0 else -abs(step)
    cmds = (f'PLOP\nG\n\nLOAD foil.dat\nPPAR\nN {panels}\n\n\nPANE\nOPER\nVISC {reynolds:.6g}\nVPAR\nN {ncrit}\n\n'
            f'ITER {iterations}\nPACC\npolar.txt\n\nASEQ {alpha_start} {alpha_end} {step}\nPACC\n\nQUIT\n')
    # Reuse a completed sweep only when the foil and commands are byte-identical (XFOIL is deterministic).
    cached = all((folder/f).exists() for f in ('foil.dat', 'commands.in', 'polar.txt', 'xfoil.log')) and \
        (folder/'foil.dat').read_text() == foil and (folder/'commands.in').read_text() == cmds
    if not cached:
        (folder/'foil.dat').write_text(foil)
        (folder/'polar.txt').unlink(missing_ok=True)
        (folder/'commands.in').write_text(cmds)
    try:
        if cached:
            raise FileExistsError
        p = subprocess.run([str(XFOIL)], input=cmds, cwd=folder, text=True, capture_output=True, timeout=timeout,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        (folder/'xfoil.log').write_text(p.stdout)
    except FileExistsError:
        pass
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


def viterna_360(rows, cd_max=2.0, reverse_factor=.7, grid=None):
    """Extend a converged XFOIL range to -180..180 deg (Viterna-Corrigan beyond the last converged
    angles, reversed-flow mirror with a 0.7 lift factor beyond +/-90 deg). Cm is set to 0 outside the
    XFOIL range (QBlade LLFVW does not use Cm for power). Returns (alpha, cl, cd, cm) arrays.
    """
    rows = sorted(rows, key=lambda r: r['alpha'])
    a = np.array([r['alpha'] for r in rows]); cl = np.array([r['cl'] for r in rows])
    cd = np.array([r['cd'] for r in rows]); cm = np.array([r['cm'] for r in rows])
    grid = np.arange(-180., 180.01, .5) if grid is None else grid

    def viterna(alpha, a_s, cl_s, cd_s):
        s = math.radians(a_s)
        A2 = (cl_s-cd_max*math.sin(s)*math.cos(s))*math.sin(s)/math.cos(s)**2
        B2 = (cd_s-cd_max*math.sin(s)**2)/math.cos(s)
        x = np.radians(alpha)
        return cd_max/2*np.sin(2*x)+A2*np.cos(x)**2/np.sin(x), cd_max*np.sin(x)**2+B2*np.cos(x)

    def positive_branch(alpha, a_s, cl_s, cd_s):
        """Viterna on (a_s, 90], mirrored for (90, 180] (flow from the TE)."""
        alpha = np.asarray(alpha, float)
        out_cl, out_cd = np.empty_like(alpha), np.empty_like(alpha)
        lo = alpha <= 90
        out_cl[lo], out_cd[lo] = viterna(np.clip(alpha[lo], a_s+1e-6, 90), a_s, cl_s, cd_s)
        m = 180-alpha[~lo]
        vcl, vcd = viterna(np.clip(m, a_s+1e-6, 90), a_s, cl_s, cd_s)
        small = m <= a_s   # near 180: reversed thin-foil behaviour from the attached data
        vcl = np.where(small, np.interp(m, a, cl), vcl); vcd = np.where(small, np.interp(m, a, cd), vcd)
        out_cl[~lo], out_cd[~lo] = -reverse_factor*vcl, vcd
        return out_cl, out_cd

    CL, CD, CM = np.interp(grid, a, cl), np.interp(grid, a, cd), np.interp(grid, a, cm)
    hi, lo = grid > a[-1], grid < a[0]
    CL[hi], CD[hi] = positive_branch(grid[hi], a[-1], cl[-1], cd[-1])
    nl, nd = positive_branch(-grid[lo], -a[0], -cl[0], cd[0])
    CL[lo], CD[lo] = -nl, nd
    CM[hi | lo] = 0.
    return grid, CL, CD, CM


def write_qblade_polar(path, tables, name, thickness_pct, foil_name='../Airfoils/foil.afl'):
    """Non-decomposed QBlade multi-Re polar: tables = {Re: (alpha, cl, cd, cm)} on a shared alpha grid."""
    res = sorted(tables)
    alpha = tables[res[0]][0]
    head = ['----------------------------------------QBlade Multi RE Polar File--------------------------------------------------',
            'Generated by aero/profile_polars.py', '',
            '----------------------------------------Object Names----------------------------------------------------------------',
            f'{name:<70} POLARNAME          - the polar name',
            f'{foil_name:<70} FOILNAME           - the airfoil name to which the polar(s) belong OR path to airfoil file', '',
            '----------------------------------------Parameters------------------------------------------------------------------',
            f'{thickness_pct:<50.2f} THICKNESS          - the thickness of the airfoil in % of chord',
            f'{"false":<50} ISDECOMPOSED       - is the polar decomposed (imports Cl_Sep, Cl_att and f_st columns) [bool]',
            'REYNOLDS            '+''.join(f'{r:<20.4E}' for r in res)+'- the list of Reynolds numbers for the imported polars', '',
            '----------------------------------------Polar Data------------------------------------------------------------------',
            'AOA                 '+'CL                  CD                  CM                  '*len(res)]
    body = []
    for i, al in enumerate(alpha):
        body.append(f'{al:<20.6f}'+''.join(f'{tables[r][1][i]:<20.6f}{tables[r][2][i]:<20.6f}{tables[r][3][i]:<20.6f}' for r in res))
    Path(path).write_text('\n'.join(head+body)+'\n')


REYNOLDS = (3e4, 6e4, 1e5, 2e5, 3.6e5)
# Fixed deterministic recipe (developed on station 8, preregistered in PREREGISTRATION.md):
# per side, try these (start, panels) variants in order and keep the one with most converged points.
VARIANTS = ((0., 200), (3., 200), (3., 160))


def converged_side(xy, reynolds, folder, sign):
    best = []
    for start, panels in VARIANTS:
        rows = xfoil_sweep(xy, reynolds, Path(folder)/f'{"pos" if sign > 0 else "neg"}_s{start:g}_p{panels}',
                           sign*25., alpha_start=sign*start if start else 0., panels=panels, iterations=300)
        rows = [r for r in rows if sign*r['alpha'] >= 0]
        if len(rows) > len(best):
            best = rows
    return best


def polar_table(xy, reynolds, folder, cd_max=2.0):
    pos, neg = converged_side(xy, reynolds, folder, 1), converged_side(xy, reynolds, folder, -1)
    merged = {round(r['alpha'], 3): r for r in neg}
    merged.update({round(r['alpha'], 3): r for r in pos})
    rows = sorted(merged.values(), key=lambda r: r['alpha'])
    a = [r['alpha'] for r in rows]
    cover = (min(a), max(a)) if a else None
    # Contiguity: largest gap between consecutive converged angles.
    gap = max(np.diff(a)) if len(a) > 1 else None
    return {'reynolds': reynolds, 'rows': rows, 'coverage_deg': cover, 'max_gap_deg': gap,
            'table': viterna_360(rows, cd_max=cd_max) if len(rows) > 5 else None}


def build_unwrapped_polar(station, out, cd_max=2.0, source=SOURCE):
    """XFOIL on the unwrapped section at every Reynolds number; writes .plr, .afl and coverage.json."""
    import json as _json
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    u = unwrap(station, source=source)
    write_afl(out/'foil.afl', u['foil'], f'{Path(source).stem}_s{station}_unwrapped')
    results = {re: polar_table(u['foil'], re, out/'xfoil'/f're{int(re)}', cd_max) for re in REYNOLDS}
    usable = {re: r['table'] for re, r in results.items() if r['table'] is not None
              and r['coverage_deg'][0] <= -15 and r['coverage_deg'][1] >= 15 and r['max_gap_deg'] <= 2.}
    name = f'{Path(source).stem}_s{station}_unwrapped_cdmax{cd_max:g}'
    if usable:
        write_qblade_polar(out/f'{name}.plr', usable, name, 100*describe(u['foil'])['t_over_c'])
    coverage = {'station': station, 'cd_max': cd_max, 'placement': {k: v for k, v in u.items() if k != 'foil'},
                'shape': describe(u['foil']),
                'tables': {str(int(re)): {'coverage_deg': r['coverage_deg'], 'max_gap_deg': r['max_gap_deg'],
                                          'points': len(r['rows']), 'used': re in usable,
                                          'cl_at_0': float(np.interp(0., [x['alpha'] for x in r['rows']], [x['cl'] for x in r['rows']])) if r['rows'] else None}
                           for re, r in results.items()},
                'polar_file': f'{name}.plr' if usable else None}
    (out/'coverage.json').write_text(_json.dumps(coverage, indent=1)+'\n')
    return coverage


SHELDAHL = Path('output/qblade_reference/20261111/vendor_export/Polars/NACA_0021_MultiRePolar.plr')
DEEP_STALL_DEG = 30.


def sheldahl():
    from aero.qblade_reference import QBladePolar
    return QBladePolar(SHELDAHL, re_interpolation='log')


def stall_angle(ref, reynolds):
    """First local maximum of the Sheldahl NACA 0021 lift curve above 2 deg (log-Re interpolated)."""
    grid = np.arange(2., 20.01, .25)
    cl = np.array([ref.lookup(a, reynolds)['cl'] for a in grid])
    for i in range(1, len(cl)-1):
        if cl[i] >= cl[i-1] and cl[i] > cl[i+1]:
            return float(grid[i])
    return float(grid[np.argmax(cl)])


def hybrid_table(rows, reynolds, ref=None, grid=None):
    """XFOIL inside +/-alpha_s, Sheldahl stall/post-stall outside, offset-blended to 30 deg.

    Returns (alpha, cl, cd, cm) and the stall angle; None if XFOIL does not cover +/-alpha_s with gaps <= 2 deg.
    """
    ref = ref or sheldahl()
    grid = np.arange(-180., 180.01, .5) if grid is None else grid
    a_s = stall_angle(ref, reynolds)
    rows = sorted(rows, key=lambda r: r['alpha'])
    a = np.array([r['alpha'] for r in rows])
    inside = a[(a >= -a_s-1e-9) & (a <= a_s+1e-9)]
    if len(inside) < 3 or inside.min() > -a_s+.5 or inside.max() < a_s-.5 or np.diff(inside).max() > 2.:
        return None, a_s
    xcl, xcd, xcm = (np.interp(grid, a, [r[k] for r in rows]) for k in ('cl', 'cd', 'cm'))
    S = [ref.lookup(float(x), reynolds) for x in grid]
    scl, scd = np.array([s['cl'] for s in S]), np.array([s['cd'] for s in S])
    cl, cd, cm = scl.copy(), scd.copy(), np.zeros_like(grid)
    att = np.abs(grid) <= a_s
    cl[att], cd[att], cm[att] = xcl[att], xcd[att], xcm[att]
    for sign in (1, -1):
        edge = sign*a_s
        dcl = np.interp(edge, a, [r['cl'] for r in rows])-ref.lookup(edge, reynolds)['cl']
        dcd = np.interp(edge, a, [r['cd'] for r in rows])-ref.lookup(edge, reynolds)['cd']
        band = (sign*grid > a_s) & (sign*grid < DEEP_STALL_DEG)
        w = (DEEP_STALL_DEG-sign*grid[band])/(DEEP_STALL_DEG-a_s)
        cl[band] += dcl*w; cd[band] += dcd*w
    return (grid, cl, cd, cm), a_s


def build_hybrid_polar(station, out, source=SOURCE, reynolds=(3e4, 6e4, 1e5, 2e5), stall_source='qblade_naca0021'):
    """Hybrid polar for the unwrapped section of one design; reuses an existing XFOIL folder layout."""
    import json as _json
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    u = unwrap(station, source=source)
    write_afl(out/'foil.afl', u['foil'], 'unwrapped')
    if stall_source == 'qblade_naca0021':
        ref = sheldahl()
    else:
        from aero.cactus_polars import CactusPolar, verify
        verify(); ref = CactusPolar(stall_source)
    tables, info = {}, {}
    for re in reynolds:
        pos = converged_side(u['foil'], re, out/'xfoil'/f're{int(re)}', 1)
        neg = converged_side(u['foil'], re, out/'xfoil'/f're{int(re)}', -1)
        merged = {round(r['alpha'], 3): r for r in neg}; merged.update({round(r['alpha'], 3): r for r in pos})
        table, a_s = hybrid_table(list(merged.values()), re, ref)
        info[str(int(re))] = {'stall_angle_deg': a_s, 'xfoil_points': len(merged), 'used': table is not None}
        if table is not None:
            tables[re] = table
    name = f'{Path(source).stem}_s{station}_hybrid'+('' if stall_source == 'qblade_naca0021' else '_'+stall_source.lower())
    if tables:
        write_qblade_polar(out/f'{name}.plr', tables, name, 100*describe(u['foil'])['t_over_c'])
    coverage = {'source': str(source), 'station': station, 'method': 'hybrid_xfoil_attached_sheldahl_stall_v1', 'stall_source': stall_source,
                'placement': {k: v for k, v in u.items() if k != 'foil'}, 'shape': describe(u['foil']),
                'tables': info, 'polar_file': f'{name}.plr' if tables else None}
    (out/'coverage.json').write_text(_json.dumps(coverage, indent=1)+'\n')
    return coverage


def naca0021_contour(n=161):
    """Closed-TE NACA 0021, TE -> upper -> LE -> lower -> TE (XFOIL order), closed."""
    beta = np.linspace(0, math.pi, n)
    x = .5*(1-np.cos(beta))
    y = 5*.21*(.2969*np.sqrt(x)-.1260*x-.3516*x**2+.2843*x**3-.1036*x**4)
    return np.vstack([np.column_stack([x[::-1], y[::-1]]), np.column_stack([x[1:], -y[1:]])])


def xfoil_reliability_check(out=OUTPUT/'xfoil_reliability'):
    """XFOIL with the fixed recipe on NACA 0021 vs archived measured data (Re 2.7e5), plus the
    symmetric-foil Cl(0) = 0 check at the low Reynolds numbers used for the helical sections."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    foil = naca0021_contour()
    ref = Path('references/aero/naca0021_nlr311')
    meas_cl = np.loadtxt(ref/'cl_exp_data_Re_270k.txt', delimiter=',')
    meas_cd = np.loadtxt(ref/'cd_exp_data_Re_270k.txt', delimiter=',')
    result = {}
    for re in (3e4, 6e4, 1e5, 2.7e5):
        t = polar_table(foil, re, out/f're{int(re)}')
        rows = t['rows']
        a = np.array([r['alpha'] for r in rows]); cl = np.array([r['cl'] for r in rows]); cd = np.array([r['cd'] for r in rows])
        entry = {'coverage_deg': t['coverage_deg'], 'max_gap_deg': t['max_gap_deg'], 'points': len(rows),
                 'cl_at_0': float(np.interp(0, a, cl)) if len(a) else None,
                 'cl_odd_asymmetry_max': float(max(abs(np.interp(x, a, cl)+np.interp(-x, a, cl)) for x in np.arange(0, 10.5, .5)))
                 if len(a) and a.min() <= -10 and a.max() >= 10 else None}
        if re == 2.7e5 and len(a):
            m = (meas_cl[:, 0] >= max(0, a.min())) & (meas_cl[:, 0] <= a.max())
            entry['measured_cl'] = [[float(x), float(y), float(np.interp(x, a, cl))] for x, y in meas_cl[m]]
            md = (meas_cd[:, 0] >= max(0, a.min())) & (meas_cd[:, 0] <= a.max())
            entry['measured_cd'] = [[float(x), float(y), float(np.interp(x, a, cd))] for x, y in meas_cd[md]]
            entry['measured_clmax'] = float(meas_cl[:, 1].max())
            entry['measured_clmax_alpha'] = float(meas_cl[np.argmax(meas_cl[:, 1]), 0])
            entry['xfoil_clmax'] = float(cl.max()); entry['xfoil_clmax_alpha'] = float(a[np.argmax(cl)])
        result[str(int(re))] = entry
    (out/'summary.json').write_text(json.dumps(result, indent=1)+'\n')
    return result


def write_afl(path, xy, name='foil'):
    Path(path).write_text(name+'\n'+''.join(f'{x:.8f} {y:.8f}\n' for x, y in xy))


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
