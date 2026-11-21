"""What-if: larger rotor (chord and height x2) combined with lower solidity, information only.

Scope: output/helical_qblade/20261121/combined_whatif/SCOPE.md. Nothing here changes CAD or approved bounds.
Usage: python -m aero.combined_whatif
"""
import json
import shutil

from aero import helical_qblade_v2 as h
from aero import helical_wind_sweep as ws
from aero import rvat_qblade as rq

OUTPUT = h.OUTPUT/'combined_whatif'
K = 2.
BASE_C_OVER_R = .80
VARIANTS = [(.35, 3), (.35, 2), (.25, 3)]
TSRS = (2.0, 2.5, 3.0, 3.5)
WIND = 6.


def stations(route, c_over_r):
    kr = K*BASE_C_OVER_R/c_over_r
    return [(z*K, c*K, r*kr, tw, circ, pa, pol) for z, c, r, tw, circ, pa, pol in ws.stations(route)], kr


def run(route, c_over_r, blades, tsr):
    folder = OUTPUT/'cases'/f'{route}_cR{c_over_r:.2f}_N{blades}_tsr{tsr:.1f}'
    if not (folder/'history.csv').exists():
        st, kr = stations(route, c_over_r)
        rq.write_case(folder, tsr, speed=WIND, dynstall='oye', dphi_deg=5., revolutions=h.REVS, panels=20,
                      stations=st, blades=blades, rho=h.RHO, nu=h.NU, radius_ref=h.R_REF*kr, two_point=False)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    m = rq.window_means(folder)
    re_blade = tsr*WIND*.1*K/h.NU
    return {**m, 'periodic': abs(m['cp_change']) <= .01, 'gamma_capped': m['max_gamma_iterations'] >= 100,
            're_blade_approx': re_blade, 'above_2e5_table': re_blade > 2e5,
            'solidity': blades*c_over_r/2}


def main():
    out = {}
    for route in ws.ROUTES:
        for c_over_r, n in VARIANTS:
            out.setdefault(route, {})[f'cR{c_over_r:.2f}_N{n}'] = {str(t): run(route, c_over_r, n, t) for t in TSRS}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT/'results.json').write_text(json.dumps(out, indent=1)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8), sharey=True)
    for ax, route in zip(axes, ws.ROUTES):
        for key, pts in out[route].items():
            ax.plot(TSRS, [pts[str(t)]['cp_last3'] for t in TSRS], '-o', ms=4, label=key)
            for t in TSRS:
                p = pts[str(t)]
                if p['gamma_capped'] or not p['periodic']:
                    ax.plot([t], [p['cp_last3']], 'x', color='k')
        ax.axhline(0, color='k', lw=.5); ax.grid(alpha=.3); ax.set_xlabel('TSR')
        ax.set_title({'hybrid': 'Hybrid polar (realistic low-Re stall)', 'unwrapped': 'XFOIL-only (optimistic stall)'}[route], fontsize=9)
    axes[0].set_ylabel('Cp, blade-only QBlade 3D, 6 m/s'); axes[0].legend(fontsize=7)
    fig.suptitle('What-if: chord and height x2 with lower solidity; x = capped or not periodic', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'cp_combined.png', dpi=140); plt.close(fig)
    return out


if __name__ == '__main__':
    main()
