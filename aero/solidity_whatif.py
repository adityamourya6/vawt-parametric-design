"""What-if: the corrected 3D helical model at lower solidity (larger radius, same sections), information only.

Scope: output/helical_qblade/20261121/solidity_whatif/SCOPE.md. Nothing here changes CAD or approved bounds.
"""
import json
import shutil
import sys
from pathlib import Path

from aero import helical_qblade_v2 as h
from aero import helical_wind_sweep as ws
from aero import rvat_qblade as rq

OUTPUT = h.OUTPUT/'solidity_whatif'
BASE_C_OVER_R = .80           # unwrapped chord / mapped QC radius of doe1105base (about 0.101 / 0.126)
VARIANTS = [(.5, 3), (.35, 3), (.25, 3), (.35, 2)]
TSRS = (1.5, 2.0, 2.5, 3.0)
WIND = 6.


def stations(route, c_over_r):
    k = BASE_C_OVER_R/c_over_r
    return [(z, c, r*k, tw, circ, pa, pol) for z, c, r, tw, circ, pa, pol in ws.stations(route)], k


def run(route, c_over_r, blades, tsr):
    folder = OUTPUT/'cases'/f'{route}_cR{c_over_r:.2f}_N{blades}_tsr{tsr:.1f}'
    if not (folder/'history.csv').exists():
        st, k = stations(route, c_over_r)
        rq.write_case(folder, tsr, speed=WIND, dynstall='oye', dphi_deg=5., revolutions=h.REVS, panels=20,
                      stations=st, blades=blades, rho=h.RHO, nu=h.NU, radius_ref=h.R_REF*k, two_point=False)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    m = rq.window_means(folder)
    return {**m, 'periodic': abs(m['cp_change']) <= .01, 'gamma_capped': m['max_gamma_iterations'] >= 100}


def main():
    out = {}
    for route in ws.ROUTES:
        for c_over_r, n in VARIANTS:
            key = f'cR{c_over_r:.2f}_N{n}'
            out.setdefault(route, {})[key] = {str(t): run(route, c_over_r, n, t) for t in TSRS}
    (OUTPUT/'results.json').write_text(json.dumps(out, indent=1)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8), sharey=True)
    for ax, route in zip(axes, ws.ROUTES):
        for key, pts in out[route].items():
            ax.plot(TSRS, [pts[str(t)]['cp_last3'] for t in TSRS], '-o', ms=4, label=key)
        ax.axhline(0, color='k', lw=.5); ax.grid(alpha=.3); ax.set_xlabel('TSR (on scaled outer radius)')
        ax.set_title({'hybrid': 'Hybrid polar (realistic low-Re stall)', 'unwrapped': 'XFOIL-only (optimistic stall)'}[route], fontsize=9)
    axes[0].set_ylabel('Cp, blade-only QBlade 3D, 6 m/s'); axes[0].legend(fontsize=7)
    fig.suptitle('What-if: same helical sections at lower solidity (larger radius). Current design c/R about 0.80, N = 3', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'cp_vs_solidity.png', dpi=140); plt.close(fig)
    return out


if __name__ == '__main__':
    main()
