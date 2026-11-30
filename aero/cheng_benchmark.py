"""QBlade polar routes vs the measured helical rotor of Cheng et al. 2017 (chord Re 60,800).

Preregistration: output/rotor_validation/20261121/cheng_helical/PREREGISTRATION.md
Usage: python -m aero.cheng_benchmark
"""
import json
import shutil
from pathlib import Path

import numpy as np

from aero import profile_polars as pp
from aero import rvat_qblade as rq
from aero.low_re_measured_check import naca00xx_contour

OUTPUT = Path('output/rotor_validation/20261121/cheng_helical')
REF = json.loads(Path('references/aero/cheng2017_helical/measured_cp.json').read_text())
BLADES, CHORD, RADIUS, HEIGHT, PHASE = 4, .10, .21, .54, 70.
RHO, NU = 1.225, 1.5e-5
SPEED = 60800*NU/CHORD                         # chord Re interpreted as U*c/nu (preregistered)
TSRS = tuple(p['tsr'] for p in REF['measured'])
GRID = np.arange(-180., 180.01, .5)
X_RE = (3e4, 6e4, 1e5, 2e5, 3.6e5)
H_RE = (3e4, 6e4, 1e5, 2e5)
S_RE = (2e4, 4e4, 8e4, 1.6e5, 3.6e5)
ROUTES = ('X', 'H', 'S')


def stations(n=21):
    z = np.linspace(0., HEIGHT, n)
    return [(float(h), CHORD, RADIUS, 0., float(PHASE*h/HEIGHT), .25) for h in z]


def build_polars():
    from aero.cactus_polars import CactusPolar, verify
    verify()
    out = OUTPUT/'polars'; out.mkdir(parents=True, exist_ok=True)
    foil = naca00xx_contour(.18)
    pp.write_afl(out/'foil.afl', foil, 'naca0018')
    ref = CactusPolar('NACA_0018')
    files, info = {}, {}
    xrows = {re: pp.polar_table(foil, re, out/'xfoil'/f're{int(re)}') for re in X_RE}
    usable = {re: t['table'] for re, t in xrows.items() if t['table'] is not None
              and t['coverage_deg'][0] <= -15 and t['coverage_deg'][1] >= 15 and t['max_gap_deg'] <= 2.}
    info['X'] = {str(int(re)): {'coverage_deg': t['coverage_deg'], 'max_gap_deg': t['max_gap_deg'], 'used': re in usable}
                 for re, t in xrows.items()}
    pp.write_qblade_polar(out/'naca0018_X.plr', usable, 'naca0018_X', 18.)
    files['X'] = out/'naca0018_X.plr'
    htab = {}
    info['H'] = {}
    for re in H_RE:
        table, a_s = pp.hybrid_table(xrows[re]['rows'], re, ref)
        info['H'][str(int(re))] = {'stall_angle_deg': a_s, 'used': table is not None}
        if table is not None:
            htab[re] = table
    pp.write_qblade_polar(out/'naca0018_H.plr', htab, 'naca0018_H', 18.)
    files['H'] = out/'naca0018_H.plr'
    stab = {}
    for re in S_RE:
        rows = [ref.lookup(float(a), re) for a in GRID]
        stab[re] = (GRID, np.array([r['cl'] for r in rows]), np.array([r['cd'] for r in rows]), np.zeros_like(GRID))
    pp.write_qblade_polar(out/'naca0018_S.plr', stab, 'naca0018_S', 18.)
    files['S'] = out/'naca0018_S.plr'
    (out/'coverage.json').write_text(json.dumps(info, indent=1)+'\n')
    return files


def run(route, tsr, files):
    folder = OUTPUT/'cases'/f'{route}_tsr{tsr:.3f}'
    if not (folder/'history.csv').exists():
        rq.write_case(folder, tsr, speed=SPEED, dynstall='oye', dphi_deg=5., revolutions=24, panels=20,
                      stations=stations(), blades=BLADES, polar=files[route], airfoil=OUTPUT/'polars'/'foil.afl',
                      rho=RHO, nu=NU, radius_ref=RADIUS, two_point=True)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    m = rq.window_means(folder)
    return {**m, 'periodic': abs(m['cp_change']) <= .01, 'gamma_capped': m['max_gamma_iterations'] >= 100}


def evaluate(results):
    meas = {p['tsr']: p['cp'] for p in REF['measured']}
    gates = {}
    for route, pts in results.items():
        cp = {t: pts[f'{t:.3f}']['cp_last3'] for t in TSRS}
        peak_t = max(cp, key=cp.get)
        rms = float(np.sqrt(np.mean([(cp[t]-meas[t])**2 for t in TSRS])))
        g = {'B0_periodic': all(pts[f'{t:.3f}']['periodic'] for t in TSRS),
             'gamma_capped_points': [t for t in TSRS if pts[f'{t:.3f}']['gamma_capped']],
             'model_peak_tsr': peak_t, 'model_peak_cp': cp[peak_t],
             'B1_peak_location': peak_t in (1.46, 1.801, 2.3),
             'B2_peak_level': abs(cp[peak_t]-.1198) <= .04, 'peak_error': cp[peak_t]-.1198,
             'rms': rms, 'B3_curve': rms <= .04,
             'mean_bias': float(np.mean([cp[t]-meas[t] for t in TSRS]))}
        g['pass'] = g['B0_periodic'] and g['B1_peak_location'] and g['B2_peak_level'] and g['B3_curve']
        gates[route] = g
    return gates


def plot(results):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.plot(TSRS, [p['cp'] for p in REF['measured']], 'ks-', label='Measured (Cheng et al. 2017 / Heo et al. 2016)')
    for route, c, lab in (('X', 'C0', 'QBlade, XFOIL-only'), ('H', 'C3', 'QBlade, hybrid (XFOIL + Sheldahl stall)'),
                          ('S', 'C2', 'QBlade, Sheldahl NACA 0018 tables')):
        ax.plot(TSRS, [results[route][f'{t:.3f}']['cp_last3'] for t in TSRS], 'o--', color=c, label=lab)
    ax.axhline(0, color='k', lw=.5); ax.grid(alpha=.3); ax.legend(fontsize=7)
    ax.set_xlabel('TSR'); ax.set_ylabel('Cp (blade-only for QBlade)')
    ax.set_title('Helical 4-blade NACA 0018 rotor, Nc/2R = 0.95, chord Re 6.1e4', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'cp_vs_measured.png', dpi=140); plt.close(fig)


def main():
    files = build_polars()
    results = {route: {f'{t:.3f}': run(route, t, files) for t in TSRS} for route in ROUTES}
    gates = evaluate(results)
    (OUTPUT/'results.json').write_text(json.dumps({'speed_m_s': SPEED, 'results': results, 'gates': gates},
                                                  indent=1, default=str)+'\n')
    plot(results)
    print(json.dumps(gates, indent=1, default=str))


if __name__ == '__main__':
    main()
