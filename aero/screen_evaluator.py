"""Screening evaluator (plans/SCREEN_AND_CONFIRM.md section 1): any design -> QBlade max Cp over a tip-speed-ratio grid.

UNVALIDATED SCREEN: RMS error 0.06-0.3 on two measured rotors (output/rotor_validation/20261121/evaluator_day/REPORT.md).
Its numbers rank designs only and are never quoted as performance.

Fixed set-up: LLFVW, OYE dynamic stall, 2-point correction off, 5 deg step, 24 revolutions, 20 panels; conformally
unwrapped stations (profile_polars.unwrap); Sheldahl & Klimas NACA 0015 tables over 360 deg (CACTUS archive).
"""
import json
import shutil
from pathlib import Path

import numpy as np

from aero import profile_polars as pp
from aero import rvat_qblade as rq
from aero.low_re_measured_check import naca00xx_contour

ROOT = Path('output/screening')
POLAR = ROOT/'polars'/'naca0015_S.plr'
FOIL = ROOT/'polars'/'naca0015.afl'
TSRS = (1.0, 1.25, 1.5, 1.75, 2.0)
OBJECTIVE_TSRS = (1.0, 1.25, 1.5, 1.75)
WIND, RHO, NU = 6., 1.225, 1.5e-5
RE_TABLES = (2e4, 4e4, 8e4, 1.6e5, 3.6e5, 7e5)
SETUP = {'dynstall': 'oye', 'two_point': False, 'dphi_deg': 5., 'revolutions': 24, 'panels': 20,
         'polar': 'Sheldahl NACA 0015', 'id': 'qblade-screen-v1', 'objective': 'mean Cp, TSR 1.0-1.75 (A1)'}


def build_polar():
    if POLAR.exists():
        return POLAR
    from aero.cactus_polars import CactusPolar, verify
    verify()
    ref = CactusPolar('NACA_0015')
    grid = np.arange(-180., 180.01, .5)
    tables = {}
    for re in RE_TABLES:
        rows = [ref.lookup(float(a), re) for a in grid]
        tables[re] = (grid, np.array([r['cl'] for r in rows]), np.array([r['cd'] for r in rows]), np.zeros_like(grid))
    POLAR.parent.mkdir(parents=True, exist_ok=True)
    pp.write_qblade_polar(POLAR, tables, 'naca0015_S', 15.)
    pp.write_afl(FOIL, naca00xx_contour(.15), 'naca0015')
    return POLAR


def stations(source):
    rows, prev, base = [], None, None
    n = len(json.loads(Path(source).read_text())['stations'])
    for s in range(n):
        u = pp.unwrap(s, source=source)
        lead = u['qc_lead_deg']
        if prev is not None:
            lead += 360*round((prev-lead)/360)
        prev = lead
        base = lead if base is None else base
        rows.append((u['height_m'], u['chord_m'], u['qc_radius_m'], u['twist_le_out_deg'], lead-base, .25))
    return rows


def evaluate(geometry, params, workdir=None, tsrs=TSRS, wind=WIND):
    """Returns {'objective', 'valid', 'details'} for the optimiser / distributed runner."""
    build_polar()
    name = geometry.get('design', {}).get('name', 'design') if isinstance(geometry.get('design'), dict) else 'design'
    work = Path(workdir or ROOT/'cases'/name)
    work.mkdir(parents=True, exist_ok=True)
    src = work/'sections.json'
    src.write_text(json.dumps(geometry))
    st = stations(src)
    r_ref = float(geometry['reference_geometry']['radius_m'])
    points = {}
    for t in tsrs:
        f = work/f'tsr{t:.2f}'
        if not (f/'history.csv').exists():
            rq.write_case(f, t, speed=wind, dynstall=SETUP['dynstall'], dphi_deg=SETUP['dphi_deg'],
                          revolutions=SETUP['revolutions'], panels=SETUP['panels'], stations=st,
                          blades=int(params['blade_count']), polar=POLAR, airfoil=FOIL, rho=RHO, nu=NU,
                          radius_ref=r_ref, two_point=SETUP['two_point'])
            status = rq.run_case(f, timeout=7200)
            (f/'results.txt').unlink(missing_ok=True)
            for sub in ('Polars', 'Airfoils'):
                shutil.rmtree(f/sub, ignore_errors=True)
            if status['returncode'] != 0 or not (f/'history.csv').exists():
                points[str(t)] = {'cp': None, 'periodic': False, 'error': 'qblade failed'}
                continue
        m = rq.window_means(f)
        points[str(t)] = {'cp': float(m['cp_last3']), 'change': float(m['cp_change']),
                          'periodic': abs(m['cp_change']) <= .01}
    # Amendment A1 (plans/SCREEN_AND_CONFIRM.md): objective = mean Cp over the low-spin points, all must be periodic.
    used = [str(t) for t in OBJECTIVE_TSRS if str(t) in points]
    if len(used) < len(OBJECTIVE_TSRS) or not all(points[t]['periodic'] for t in used):
        return {'objective': float('nan'), 'valid': False, 'details': {'points': points, 'setup': SETUP}}
    return {'objective': float(np.mean([points[t]['cp'] for t in used])), 'valid': True,
            'details': {'objective_definition': 'mean Cp over TSR 1.0-1.75 (amendment A1)', 'points': points,
                        'setup': SETUP, 'r_ref_m': r_ref,
                        'label': 'QBlade screen, unvalidated (RMS 0.06-0.3 on measured rotors); rank only'}}
