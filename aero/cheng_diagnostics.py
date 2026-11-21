"""One-factor diagnostics of QBlade settings on the helical benchmark (not part of the preregistered test).

Scope: output/rotor_validation/20261121/cheng_helical/diagnostics/SCOPE.md
Usage: QBLADE_DEVICE=1 python -m aero.cheng_diagnostics
"""
import json
import shutil

from aero import cheng_benchmark as cb
from aero import rvat_qblade as rq

OUTPUT = cb.OUTPUT/'diagnostics'
TSRS = (1.14, 2.30)
FACTORS = {'two_point_off': dict(two_point=False), 'dynstall_off': dict(dynstall='none'),
           'dphi_2p5': dict(dphi_deg=2.5), 'panels_40': dict(panels=40)}


def run(factor, tsr):
    base = dict(dynstall='oye', dphi_deg=5., panels=20, two_point=True)
    base.update(FACTORS[factor])
    folder = OUTPUT/'cases'/f'{factor}_tsr{tsr:.2f}'
    if not (folder/'history.csv').exists():
        rq.write_case(folder, tsr, speed=cb.SPEED, revolutions=24, stations=cb.stations(), blades=cb.BLADES,
                      polar=cb.OUTPUT/'polars'/'naca0018_X.plr', airfoil=cb.OUTPUT/'polars'/'foil.afl',
                      rho=cb.RHO, nu=cb.NU, radius_ref=cb.RADIUS, **base)
        print({'case': folder.name, **rq.run_case(folder, timeout=7200)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    m = rq.window_means(folder)
    return {**m, 'periodic': abs(m['cp_change']) <= .01}


def main():
    meas = {round(p['tsr'], 2): p['cp'] for p in cb.REF['measured']}
    out = {'baseline': {}, 'factors': {}}
    for t in TSRS:
        out['baseline'][str(t)] = rq.window_means(cb.OUTPUT/'cases'/f'X_tsr{t:.3f}')
    for f in FACTORS:
        out['factors'][f] = {str(t): run(f, t) for t in TSRS}
    summary = {}
    for f, pts in out['factors'].items():
        summary[f] = {}
        for t in TSRS:
            b = out['baseline'][str(t)]['cp_last3']; gap = meas[t]-b; d = pts[str(t)]['cp_last3']-b
            summary[f][str(t)] = {'baseline': b, 'factor': pts[str(t)]['cp_last3'], 'change': d, 'gap_to_measured': gap,
                                  'dominant': abs(d) > .5*abs(gap), 'periodic': pts[str(t)]['periodic']}
    out['summary'] = summary
    (OUTPUT/'results.json').write_text(json.dumps(out, indent=1, default=str)+'\n')
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
