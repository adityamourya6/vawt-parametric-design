"""Wind-speed (Reynolds) sensitivity of the corrected 3D QBlade helical model, both polar routes.

Scope note: output/helical_qblade/20261121/wind_sweep/SCOPE.md (information study, no acceptance gate).
Usage: python -m aero.helical_wind_sweep
"""
import json
import shutil
from pathlib import Path

from aero import helical_qblade_v2 as h
from aero import profile_polars as pp
from aero import rvat_qblade as rq

OUTPUT = h.OUTPUT/'wind_sweep'
WINDS = (4., 6., 8., 10.)
TSRS = (1.0, 1.5, 2.0)
ROUTES = ('hybrid', 'unwrapped')
UNWRAPPED_S8 = Path('output/ordering_test/20261121/polars/unwrapped/doe1105base')


def polar_folder(route, station):
    if route == 'hybrid':
        return h.polar_folder(station)
    return UNWRAPPED_S8 if station == 8 else OUTPUT/'polars_unwrapped'/f's{station}'


def build_polars():
    for s in (0, 16):
        f = polar_folder('unwrapped', s)
        if not (f/'coverage.json').exists():
            pp.build_unwrapped_polar(s, f, cd_max=2.0, source=h.SOURCE)


def stations(route):
    rows = []
    for r in h.stations():
        group = next(g for g, rng in h.GROUPS.items() if round(r[0]/.025625) in rng)
        f = polar_folder(route, group)
        cov = json.loads((f/'coverage.json').read_text())
        rows.append(r[:6]+((f/cov['polar_file'], f/'foil.afl'),))
    return rows


def run(route, wind, tsr):
    folder = OUTPUT/'cases'/f'{route}_u{wind:g}_tsr{tsr:.1f}'
    if route == 'hybrid' and wind == 6.:
        folder = h.case_folder(tsr)          # reuse the preregistered retest runs (identical inputs)
    if not (folder/'history.csv').exists():
        rq.write_case(folder, tsr, speed=wind, dynstall='oye', dphi_deg=5., revolutions=h.REVS, panels=20,
                      stations=stations(route), blades=3, rho=h.RHO, nu=h.NU, radius_ref=h.R_REF, two_point=False)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    m = rq.window_means(folder)
    return {**m, 'periodic': abs(m['cp_change']) <= .01, 'gamma_capped': m['max_gamma_iterations'] >= 100}


def sweep():
    build_polars()
    out = {route: {str(w): {str(t): run(route, w, t) for t in TSRS} for w in WINDS} for route in ROUTES}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT/'results.json').write_text(json.dumps(out, indent=1)+'\n')
    return out


def plot(out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8), sharey=True)
    for ax, route in zip(axes, ROUTES):
        for w in WINDS:
            pts = out[route][str(w)]
            ax.plot(TSRS, [pts[str(t)]['cp_last3'] for t in TSRS], '-o', ms=4, label=f'{w:g} m/s')
            for t in TSRS:
                if pts[str(t)]['gamma_capped'] or not pts[str(t)]['periodic']:
                    ax.plot([t], [pts[str(t)]['cp_last3']], 'x', color='k')
        ax.axhline(0, color='k', lw=.5); ax.grid(alpha=.3); ax.set_xlabel('TSR (R_ref 0.134 m)')
        ax.set_title({'hybrid': 'Hybrid polar (XFOIL attached + Sheldahl stall)',
                      'unwrapped': 'XFOIL-only unwrapped polar (stall delayed)'}[route], fontsize=9)
    axes[0].set_ylabel('Cp, blade-only QBlade 3D'); axes[0].legend(fontsize=7)
    fig.suptitle('doe1105base: wind-speed (Reynolds) sensitivity; x = circulation cap reached or not periodic', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'cp_vs_wind.png', dpi=140); plt.close(fig)


LOW_TSRS = (0.5, 0.75)


def low_tsr():
    """Extension (information): TSR 0.5 and 0.75 at the 6 m/s design wind, both routes."""
    out = {route: {str(t): run(route, 6., t) for t in LOW_TSRS} for route in ROUTES}
    full = json.loads((OUTPUT/'results.json').read_text())
    for route in ROUTES:
        full[route]['6.0'].update(out[route])
    (OUTPUT/'results_with_low_tsr.json').write_text(json.dumps(full, indent=1)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 4))
    for route, color in zip(ROUTES, ('C3', 'C0')):
        pts = full[route]['6.0']
        ts = sorted(pts, key=float)
        ax.plot([float(t) for t in ts], [pts[t]['cp_last3'] for t in ts], '-o', color=color, ms=4,
                label={'hybrid': 'Hybrid (realistic low-Re stall)', 'unwrapped': 'XFOIL-only (optimistic stall)'}[route])
    ax.axhline(0, color='k', lw=.5); ax.grid(alpha=.3); ax.legend(fontsize=8)
    ax.set_xlabel('TSR (R_ref 0.134 m)'); ax.set_ylabel('Cp, blade-only QBlade 3D')
    ax.set_title('doe1105base at 6 m/s including low TSR (TSR 0.5: Re below lowest table, clamped)', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'cp_vs_tsr_6ms.png', dpi=140); plt.close(fig)
    return out


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['low_tsr']:
        print(json.dumps(low_tsr(), indent=1))
    else:
        plot(sweep())
