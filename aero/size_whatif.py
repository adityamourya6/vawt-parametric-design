"""What-if: the corrected 3D helical model scaled up in size at 6 m/s, information only.

Scope: output/helical_qblade/20261121/size_whatif/SCOPE.md. Nothing here changes CAD or approved bounds.
Usage: python -m aero.size_whatif
"""
import json
import shutil

from aero import helical_qblade_v2 as h
from aero import helical_wind_sweep as ws
from aero import rvat_qblade as rq

OUTPUT = h.OUTPUT/'size_whatif'
SCALES = (2., 3., 4.)
TSRS = (1.0, 1.5, 2.0)
WIND = 6.


def stations(route, k):
    return [(z*k, c*k, r*k, tw, circ, pa, pol) for z, c, r, tw, circ, pa, pol in ws.stations(route)]


def run(route, k, tsr):
    folder = OUTPUT/'cases'/f'{route}_k{k:g}_tsr{tsr:.1f}'
    if not (folder/'history.csv').exists():
        rq.write_case(folder, tsr, speed=WIND, dynstall='oye', dphi_deg=5., revolutions=h.REVS, panels=20,
                      stations=stations(route, k), blades=3, rho=h.RHO, nu=h.NU, radius_ref=h.R_REF*k, two_point=False)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    m = rq.window_means(folder)
    re_blade = tsr*WIND*.1*k/h.NU     # omega*R*c/nu = TSR*U*c/nu, with c about 0.10 m at k = 1
    return {**m, 'periodic': abs(m['cp_change']) <= .01, 'gamma_capped': m['max_gamma_iterations'] >= 100,
            're_blade_approx': re_blade, 'above_2e5_table': re_blade > 2e5}


def main():
    base = json.loads((h.OUTPUT/'wind_sweep'/'results.json').read_text())
    out = {route: {'1': base[route]['6.0']} for route in ws.ROUTES}
    for route in ws.ROUTES:
        for k in SCALES:
            out[route][f'{k:g}'] = {str(t): run(route, k, t) for t in TSRS}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT/'results.json').write_text(json.dumps(out, indent=1)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8), sharey=True)
    for ax, route in zip(axes, ws.ROUTES):
        for k, pts in out[route].items():
            ax.plot(TSRS, [pts[str(t)]['cp_last3'] for t in TSRS], '-o', ms=4, label=f'size x{k} (D = {0.268*float(k):.2f} m)')
            for t in TSRS:
                p = pts[str(t)]
                if p['gamma_capped'] or not p['periodic']:
                    ax.plot([t], [p['cp_last3']], 'x', color='k')
        ax.axhline(0, color='k', lw=.5); ax.grid(alpha=.3); ax.set_xlabel('TSR')
        ax.set_title({'hybrid': 'Hybrid polar (XFOIL attached + Sheldahl stall)',
                      'unwrapped': 'XFOIL-only (stall delayed, optimistic)'}[route], fontsize=9)
    axes[0].set_ylabel('Cp, blade-only QBlade 3D, 6 m/s'); axes[0].legend(fontsize=7)
    fig.suptitle('What-if: whole rotor scaled up at 6 m/s (blade Re scales with size); x = capped or not periodic', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'cp_vs_size.png', dpi=140); plt.close(fig)
    return out


if __name__ == '__main__':
    main()
