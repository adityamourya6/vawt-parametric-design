"""Sensitivity of the QBlade arm loss to the arm drag level (A8 doubt 1). Not a measured ellipse polar.

Case 'naca0021': the v3 stand-in strut polar (Sheldahl NACA 0021).
Case 'cd008': the same tables with drag shifted at every Reynolds number so that Cd(alpha = 0) = 0.08, chord basis.
  0.08 (chord) = 0.3 (frontal) x 8/30: the low end of the hand estimate's frontal range converted to the 30 mm chord
  that QBlade uses. Lift is unchanged (ISSTRUTLIFT = 0 in our turbine files, so lift is not used).
Baseline, TSR 1.25, 24 revolutions, otherwise the v3 set-up. Writes output/screening/strut_sensitivity/results.json.
Usage: python tools/strut_cd_sensitivity.py [device]
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aero import profile_polars as pp                 # noqa: E402
from aero import rvat_qblade as rq                    # noqa: E402
from aero import screen_evaluator as se               # noqa: E402
from aero.cactus_polars import CactusPolar, verify    # noqa: E402

OUT = ROOT/'output/screening/strut_sensitivity'
CD0 = .08


def shifted_polar():
    p = OUT/'naca0021_cd008.plr'
    if p.exists():
        return p
    verify(); ref = CactusPolar('NACA_0021'); g = np.arange(-180., 180.01, .5); t = {}
    for re in se.RE_TABLES:
        rows = [ref.lookup(float(a), re) for a in g]
        cd = np.array([r['cd'] for r in rows]); cd0 = float(ref.lookup(0., re)['cd'])
        t[re] = (g, np.array([r['cl'] for r in rows]), cd+(CD0-cd0), np.zeros_like(g))
    pp.write_qblade_polar(p, t, 'naca0021_cd008', 21.)
    return p


def main(device=1):
    OUT.mkdir(parents=True, exist_ok=True)
    se.build_polar(); se.build_strut_polar()
    src = ROOT/'output/aero_foundation/20261109/accepted_sections/doe1105base.json'
    g = json.loads(src.read_text())
    cases = {'none': None, 'naca0021': ROOT/'output/screening/polars/naca0021_S.plr', 'cd008': shifted_polar()}
    res = {}
    for name, polar in cases.items():
        f = OUT/'cases'/name
        if not (f/'history.csv').exists():
            shutil.rmtree(f, ignore_errors=True)
            st = None if polar is None else [dict(s, polar=polar) for s in se.struts()]
            rq.write_case(f, 1.25, speed=se.WIND, dynstall='oye', dphi_deg=5., revolutions=24, panels=20,
                          stations=se.stations(src), blades=3, polar=se.POLAR, airfoil=se.FOIL, rho=se.RHO, nu=se.NU,
                          radius_ref=g['reference_geometry']['radius_m'], two_point=False, struts=st)
            rq.run_case(f, timeout=7200, device=device)
            for sub in ('Polars', 'Airfoils'):
                shutil.rmtree(f/sub, ignore_errors=True)
        m = rq.window_means(f)
        res[name] = {'cp_last3': float(m['cp_last3']), 'change': float(m['cp_change'])}
    for k in ('naca0021', 'cd008'):
        res[k]['arm_loss_cp'] = res['none']['cp_last3']-res[k]['cp_last3']
    res['label'] = 'SENSITIVITY: baseline TSR 1.25; cd008 is an assumed aligned-flow drag level, not a measured polar'
    (OUT/'results.json').write_text(json.dumps(res, indent=1)+'\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
