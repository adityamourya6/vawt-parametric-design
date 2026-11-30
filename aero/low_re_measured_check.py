"""Polar routes vs measured NACA 0018 at low Re (Rogowski et al. 2025, stated values only).

Preregistration: output/profile_polars/20261120/low_re_measured_check/PREREGISTRATION.md
Usage: python -m aero.low_re_measured_check
"""
import json
import math
from pathlib import Path

import numpy as np

from aero import profile_polars as pp

OUTPUT = pp.OUTPUT/'low_re_measured_check'
REF = Path('references/aero/rogowski2025_naca0018')
RES = (5e4, 8e4, 1e5, 1.6e5)
TOL_CL, TOL_A = .15, 2.


def naca00xx_contour(t, n=161):
    beta = np.linspace(0, math.pi, n)
    x = .5*(1-np.cos(beta))
    y = 5*t*(.2969*np.sqrt(x)-.1260*x-.3516*x**2+.2843*x**3-.1036*x**4)
    return np.vstack([np.column_stack([x[::-1], y[::-1]]), np.column_stack([x[1:], -y[1:]])])


def xfoil_peak(rows):
    pos = sorted((r for r in rows if r['alpha'] > 1.), key=lambda r: r['alpha'])
    for i in range(1, len(pos)-1):
        if pos[i]['cl'] >= pos[i-1]['cl'] and pos[i]['cl'] > pos[i+1]['cl']:
            return pos[i]['cl'], pos[i]['alpha'], True
    best = max(pos, key=lambda r: r['cl'])
    return best['cl'], best['alpha'], False


def table_peak(table):
    a, cl = table[0], table[1]
    m = (a >= 0) & (a <= 25)
    i = int(np.argmax(cl[m]))
    return float(cl[m][i]), float(a[m][i])


def run():
    from aero.cactus_polars import CactusPolar, verify
    verify()
    refs = {'H': pp.sheldahl(), 'H15': CactusPolar('NACA_0015')}
    measured = json.loads((REF/'stated_values.json').read_text())['values']
    foil = naca00xx_contour(.18)
    out = {'routes': {'X': {}, 'H': {}, 'H15': {}}, 'shared': {}}
    for re in RES:
        t = pp.polar_table(foil, re, OUTPUT/'xfoil'/f're{int(re)}')
        rows = t['rows']
        cl, a, stalled = xfoil_peak(rows)
        out['routes']['X'][str(int(re))] = {'cl_max': cl, 'alpha_deg': a, 'stall_in_range': stalled,
                                            'coverage_deg': t['coverage_deg'], 'max_gap_deg': t['max_gap_deg']}
        al, cd = [r['alpha'] for r in rows], [r['cd'] for r in rows]
        out['shared'][str(int(re))] = {'cd_at_0': float(np.interp(0., al, cd)), 'cd_at_route_X_alpha': float(np.interp(a, al, cd))}
        for k, ref in refs.items():
            table, a_s = pp.hybrid_table(rows, re, ref)
            out['routes'][k][str(int(re))] = ({'evaluable': False, 'stall_angle_deg': a_s} if table is None else
                                              dict(zip(('cl_max', 'alpha_deg'), table_peak(table)), evaluable=True, stall_angle_deg=a_s))
    # Gates
    for k, pts in out['routes'].items():
        l1, l2, score, fails = {}, {}, 0., 0
        for re, m in measured.items():
            if 'cl_max' not in m or re not in pts:
                continue
            p = pts[re]
            if not p.get('evaluable', True):
                l1[re] = l2[re] = None; fails += 1; continue
            d = p['cl_max']-m['cl_max']; l1[re] = abs(d) <= TOL_CL; score += abs(d)/TOL_CL
            ok = l1[re]
            if 'alpha_cl_max_deg' in m:
                da = p['alpha_deg']-m['alpha_cl_max_deg']; l2[re] = abs(da) <= TOL_A; score += abs(da)/TOL_A
                ok = ok and l2[re]
            fails += not ok
        out['routes'][k]['gates'] = {'L1': l1, 'L2': l2, 'points_failing': fails, 'consistent': fails <= 1,
                                     'closeness_score': score}
    out['measured'] = measured
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT/'results.json').write_text(json.dumps(out, indent=1)+'\n')
    return out


def plot(r):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.6))
    m = r['measured']
    mre = sorted((float(k) for k, v in m.items() if 'cl_max' in v))
    axes[0].plot(mre, [m[str(int(x))]['cl_max'] for x in mre], 'ks-', label='Measured (Rogowski 2025)')
    are = [x for x in mre if 'alpha_cl_max_deg' in m[str(int(x))]]
    axes[1].plot(are, [m[str(int(x))]['alpha_cl_max_deg'] for x in are], 'ks-', label='Measured')
    for k, c, lab in (('X', 'C0', 'XFOIL-only'), ('H', 'C3', 'Hybrid (Sheldahl 0021)'), ('H15', 'C1', 'Hybrid (Sheldahl 0015)')):
        pts = r['routes'][k]
        res = [x for x in RES if pts[str(int(x))].get('cl_max') is not None]
        axes[0].plot(res, [pts[str(int(x))]['cl_max'] for x in res], 'o--', color=c, label=lab)
        axes[1].plot(res, [pts[str(int(x))]['alpha_deg'] for x in res], 'o--', color=c, label=lab)
    for ax, yl in zip(axes, ('Clmax', 'Angle of Clmax (deg)')):
        ax.set_xscale('log'); ax.set_xlabel('Reynolds number'); ax.set_ylabel(yl); ax.grid(alpha=.3)
    axes[0].legend(fontsize=7)
    fig.suptitle('NACA 0018, static, increasing alpha: polar routes vs measured (low-turbulence tunnel)', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'clmax_vs_re.png', dpi=140); plt.close(fig)


if __name__ == '__main__':
    r = run()
    plot(r)
    for k, pts in r['routes'].items():
        print(k, {re: (round(v['cl_max'], 3), v['alpha_deg']) if 'cl_max' in v else v for re, v in pts.items() if re != 'gates'})
        print('  ', pts['gates'])
    print('shared', r['shared'])
