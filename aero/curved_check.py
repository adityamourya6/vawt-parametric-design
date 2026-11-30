"""Curved-blade consistency check (preregistered in output/rotor_validation/20261121/evaluator_day/PREREGISTRATION.md).

The H-rotor's straight NACA 0018 blade (c/R = 0.5) is placed on its circle and mapped with the project's conformal
unwrapping (r0 = quarter-chord radius) into its rectilinear equivalent. That foil gets route-X XFOIL polars and is
run in QBlade with the 2-point correction OFF. This is the method used for our design. The result is compared with
the same rotor run as straight sections with the 2-point correction ON (route X, OYE), the validated method.
Usage: QBLADE_DEVICE=2 python -m aero.curved_check
"""
import json
import shutil
from pathlib import Path

import numpy as np

from aero import cheng_benchmark as cb
from aero import profile_polars as pp
from aero import rvat_qblade as rq
from aero import weber_benchmark as wb
from aero.low_re_measured_check import naca00xx_contour

OUTPUT = Path('output/rotor_validation/20261121/evaluator_day/curved_check')
TSRS = (.5, .75, 1., 1.25, 1.5)


def mapped_foil():
    f = naca00xx_contour(.18)                       # TE first, XFOIL order, unit chord
    c, R = wb.CHORD, wb.RADIUS
    g = np.column_stack([(.25-f[:, 0])*c, R-f[:, 1]*c])   # x: travel direction (LE ahead); +y side faces the axis
    return pp.unwrap_contour(g, r0=R)


def build():
    out = OUTPUT/'polars'; out.mkdir(parents=True, exist_ok=True)
    u = mapped_foil()
    pp.write_afl(out/'foil.afl', u['foil'], 'naca0018_unwrapped_cR0.5')
    tables = {re: pp.polar_table(u['foil'], re, out/'xfoil'/f're{int(re)}') for re in cb.X_RE}
    usable = {re: t['table'] for re, t in tables.items() if t['table'] is not None
              and t['coverage_deg'][0] <= -15 and t['coverage_deg'][1] >= 15 and t['max_gap_deg'] <= 2.}
    pp.write_qblade_polar(out/'unwrapped_X.plr', usable, 'unwrapped_X', 100*pp.describe(u['foil'])['t_over_c'])
    info = {'placement': {k: v for k, v in u.items() if k != 'foil'}, 'shape': pp.describe(u['foil']),
            'tables': {str(int(re)): {'coverage_deg': t['coverage_deg'], 'max_gap_deg': t['max_gap_deg'], 'used': re in usable}
                       for re, t in tables.items()}}
    (out/'coverage.json').write_text(json.dumps(info, indent=1, default=str)+'\n')
    return u


def run(u, tsr):
    folder = OUTPUT/'cases'/f'unwrapped_2pt-off_tsr{tsr:.2f}'
    if not (folder/'history.csv').exists():
        st = [(float(h), u['chord_m'], u['qc_radius_m'], u['twist_le_out_deg'], 0., .25)
              for h in np.linspace(0., wb.HEIGHT, 11)]
        rq.write_case(folder, tsr, speed=wb.SPEED, dynstall='oye', dphi_deg=5., revolutions=24, panels=20,
                      stations=st, blades=wb.BLADES, polar=OUTPUT/'polars'/'unwrapped_X.plr',
                      airfoil=OUTPUT/'polars'/'foil.afl', rho=wb.RHO, nu=wb.NU, radius_ref=wb.RADIUS, two_point=False)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    return rq.window_means(folder)


def main():
    u = build()
    rows = {}
    for t in TSRS:
        new = run(u, t)
        ref = rq.window_means(wb.OUTPUT/'cases'/f'X_tsr{t:.2f}')
        rows[str(t)] = {'unwrapped_2pt_off': new['cp_last3'], 'straight_2pt_on': ref['cp_last3'],
                        'diff': new['cp_last3']-ref['cp_last3'], 'periodic': abs(new['cp_change']) <= .01}
    consistent = all(abs(r['diff']) <= .02 for r in rows.values())
    res = {'placement': {k: v for k, v in u.items() if k != 'foil'}, 'points': rows, 'CONSISTENT': consistent}
    (OUTPUT/'results.json').write_text(json.dumps(res, indent=1, default=str)+'\n')
    print(json.dumps(res, indent=1, default=str))


if __name__ == '__main__':
    main()
