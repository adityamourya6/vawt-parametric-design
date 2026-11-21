"""QBlade polar routes vs the measured small H-rotor of Weber et al. (Venkatraman et al. 2023, Fig. 27).

Preregistration: output/rotor_validation/20261121/weber_hdarrieus/PREREGISTRATION.md
Usage: python -m aero.weber_benchmark   (needs the polars built by aero.cheng_benchmark)
"""
import json
import shutil
from pathlib import Path

import numpy as np

from aero import cheng_benchmark as cb
from aero import rvat_qblade as rq

OUTPUT = Path('output/rotor_validation/20261121/weber_hdarrieus')
REF = json.loads(Path('references/aero/weber_hdarrieus/measured_cp.json').read_text())
BLADES, CHORD, RADIUS, HEIGHT = 3, .05, .10, .20
RHO, NU, SPEED = 1.225, 1.49e-5, 21.28
TSRS = (.5, .75, 1., 1.25, 1.5, 1.75, 2.)
ROUTES = cb.ROUTES
FILES = {r: cb.OUTPUT/'polars'/f'naca0018_{r}.plr' for r in ROUTES}


def stations(n=11):
    return [(float(h), CHORD, RADIUS, 0., 0., .25) for h in np.linspace(0., HEIGHT, n)]


def run(route, tsr):
    folder = OUTPUT/'cases'/f'{route}_tsr{tsr:.2f}'
    if not (folder/'history.csv').exists():
        rq.write_case(folder, tsr, speed=SPEED, dynstall='oye', dphi_deg=5., revolutions=24, panels=20,
                      stations=stations(), blades=BLADES, polar=FILES[route], airfoil=cb.OUTPUT/'polars'/'foil.afl',
                      rho=RHO, nu=NU, radius_ref=RADIUS, two_point=True)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    m = rq.window_means(folder)
    return {**m, 'periodic': abs(m['cp_change']) <= .01, 'gamma_capped': m['max_gamma_iterations'] >= 100}


def evaluate(results):
    meas = {p['tsr']: p['cp'] for p in REF['measured_curve_samples']}
    peak = REF['measured_peak']['cp']
    gates = {}
    for route, pts in results.items():
        cp = {t: pts[f'{t:.2f}']['cp_last3'] for t in TSRS}
        pt = max(cp, key=cp.get)
        rms = float(np.sqrt(np.mean([(cp[t]-meas[t])**2 for t in meas])))
        g = {'W0_periodic': all(pts[f'{t:.2f}']['periodic'] for t in TSRS),
             'gamma_capped_points': [t for t in TSRS if pts[f'{t:.2f}']['gamma_capped']],
             'model_peak_tsr': pt, 'model_peak_cp': cp[pt], 'W1_peak_location': 1.25 <= pt <= 1.75,
             'peak_error': cp[pt]-peak, 'W2_peak_level': abs(cp[pt]-peak) <= .04,
             'rms': rms, 'W3_curve': rms <= .04, 'mean_bias': float(np.mean([cp[t]-meas[t] for t in meas]))}
        g['pass'] = g['W0_periodic'] and g['W1_peak_location'] and g['W2_peak_level'] and g['W3_curve']
        gates[route] = g
    return gates


def plot(results):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.plot([p['tsr'] for p in REF['measured_curve_samples']], [p['cp'] for p in REF['measured_curve_samples']],
            'ks-', label='Measured (Weber et al., via Venkatraman et al. 2023)')
    for route, c, lab in (('X', 'C0', 'QBlade, XFOIL-only'), ('H', 'C3', 'QBlade, hybrid'), ('S', 'C2', 'QBlade, Sheldahl 0018')):
        ax.plot(TSRS, [results[route][f'{t:.2f}']['cp_last3'] for t in TSRS], 'o--', color=c, label=lab)
    ax.axhline(0, color='k', lw=.5); ax.grid(alpha=.3); ax.legend(fontsize=7)
    ax.set_xlabel('TSR'); ax.set_ylabel('Cp (blade-only, no end plates, for QBlade)')
    ax.set_title('Straight 3-blade NACA 0018 rotor, Nc/2R = 0.75, Re about 1e5', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'cp_vs_measured.png', dpi=140); plt.close(fig)


def main():
    results = {route: {f'{t:.2f}': run(route, t) for t in TSRS} for route in ROUTES}
    gates = evaluate(results)
    (OUTPUT/'results.json').write_text(json.dumps({'results': results, 'gates': gates}, indent=1, default=str)+'\n')
    plot(results)
    print(json.dumps(gates, indent=1, default=str))


if __name__ == '__main__':
    main()
