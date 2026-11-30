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
RIPPLE_TOL = .05        # amendment A4: |ripple change| between successive 3-revolution windows
GAMMA_CEILING = 100     # QBlade circulation iteration limit; steps reaching it are counted, not gated
FOIL = ROOT/'polars'/'naca0015.afl'
TSRS = (1.0, 1.25, 1.5)                 # amendment A2: tip speed ratio limited to 1.5
OBJECTIVE_TSRS = (1.0, 1.25, 1.5)
WIND, RHO, NU = 6., 1.225, 1.5e-5
RE_TABLES = (2e4, 4e4, 8e4, 1.6e5, 3.6e5, 7e5)
SETUP = {'dynstall': 'oye', 'two_point': False, 'dphi_deg': 5., 'revolutions': 24, 'panels': 20,
         'polar': 'Sheldahl NACA 0015', 'id': 'qblade-screen-v2',
         'objective': 'mean Cp and mean ripple dCq, TSR 1.0-1.5 (A2)'}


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
    work = Path(workdir or ROOT/'cases_v2'/name)    # v2 only: never reuse cached v1 (TSR to 1.75) case folders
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
                          'periodic': abs(m['cp_change']) <= .01, **ripple(f, t)}
    # Amendment A2 (plans/SCREEN_AND_CONFIRM.md): objectives over TSR 1.0-1.5, all points must be periodic.
    used = [str(t) for t in OBJECTIVE_TSRS if str(t) in points]
    if len(used) < len(OBJECTIVE_TSRS) or not all(points[t]['periodic'] for t in used):
        return {'objective': float('nan'), 'ripple_dcq': float('nan'), 'valid': False, 'ripple_valid': False,
                'details': {'points': points, 'setup': SETUP}}
    return {'objective': float(np.mean([points[t]['cp'] for t in used])),
            'ripple_dcq': float(np.mean([points[t]['ripple_dcq'] for t in used])), 'valid': True,
            'ripple_valid': all(points[t]['ripple_converged'] for t in used),
            'details': {'objective_definition': 'objective = mean Cp; ripple_dcq = mean (Qmax-Qmin)/(0.5 rho U^2 2RH R), '
                                                'TSR 1.0-1.5 (amendment A2)', 'points': points,
                        'setup': SETUP, 'r_ref_m': r_ref,
                        'label': 'QBlade screen, unvalidated (RMS 0.06-0.3 on measured rotors); rank only; '
                                 'ripple unvalidated'}}


def ripple(folder, tsr, revs=3):
    """Amendment A2 torque ripple from a QBlade power history at constant rotor speed:
    per revolution dCq = (Cp_max - Cp_min)/TSR (= (Qmax-Qmin)/(0.5 rho U^2 2RH R)), averaged over the last 
evs."""
    import csv
    case = json.loads((Path(folder)/'case.json').read_text())
    rows = list(csv.DictReader((Path(folder)/'history.csv').open()))
    p = np.array([float(r['power_W']) for r in rows])
    cp = p/(.5*case.get('rho_kg_m3', RHO)*case['area_m2']*case['speed_m_s']**3)
    n = case['steps_per_rev']
    k = min(revs, len(cp)//n)
    per = [cp[len(cp)-(i+1)*n:len(cp)-i*n] for i in range(k)]
    dcq = float(np.mean([(c.max()-c.min())/tsr for c in per]))
    mean = float(np.mean(cp[-k*n:]))
    # Amendment A4: ripple convergence is judged separately from mean power (a repeating mean can hide drifting peaks).
    prev = [cp[len(cp)-(i+1)*n:len(cp)-i*n] for i in range(k, 2*k)] if len(cp) >= 2*k*n else []
    dcq_prev = float(np.mean([(c.max()-c.min())/tsr for c in prev])) if prev else None
    change = (dcq-dcq_prev)/dcq_prev if dcq_prev else None
    g = np.array([float(r['gamma_iterations']) for r in rows[-k*n:]]) if rows and 'gamma_iterations' in rows[0] else None
    return {'ripple_dcq': dcq, 'ripple_rel': float(dcq*tsr/abs(mean)) if abs(mean) >= .02 else None,
            'ripple_dcq_prev': dcq_prev, 'ripple_change_rel': change,
            'ripple_converged': change is not None and abs(change) <= RIPPLE_TOL,
            'gamma_ceiling_steps': int((g >= GAMMA_CEILING).sum()) if g is not None else None, 'gamma_steps': k*n}


# --- qblade-screen-v3 (plans/SCREEN_AND_CONFIRM.md amendment A8): v2 + support arms + power output ---------------
STRUT_POLAR = ROOT/'polars'/'naca0021_cd008.plr'  # A8: NACA 0021 tables, drag shifted so Cd(0) = 0.08 (chord basis), ASSUMED
STRUT_CD0 = .08                                    # = 0.3 frontal x 8/30; aligned-flow level, not a measured ellipse polar
STRUT_FOIL = ROOT/'polars'/'naca0021.afl'
STRUT_Y_M = (0.05986123084621727, 0.35986123084621727)   # MATHEMATICAL_MODEL.md section 7 arm stations
STRUT_CHORD_M, STRUT_HUB_M = 0.030, 0.0225
SETUP_V3 = dict(SETUP, id='qblade-screen-v3', struts='2 per blade, chord 30 mm, NACA 0021 tables with Cd(0) = 0.08 chord basis (assumed)',
                objective='mean Cp (with arms) and mean ripple dCq, TSR 1.0-1.5; power in W at 6 m/s')


def build_strut_polar():
    if STRUT_POLAR.exists():
        return STRUT_POLAR
    from aero.cactus_polars import CactusPolar, verify
    verify()
    ref = CactusPolar('NACA_0021')
    grid = np.arange(-180., 180.01, .5)
    tables = {}
    for re in RE_TABLES:
        rows = [ref.lookup(float(a), re) for a in grid]
        cd = np.array([r['cd'] for r in rows])+(STRUT_CD0-float(ref.lookup(0., re)['cd']))
        tables[re] = (grid, np.array([r['cl'] for r in rows]), cd, np.zeros_like(grid))
    pp.write_qblade_polar(STRUT_POLAR, tables, 'naca0021_cd008', 21.)
    pp.write_afl(STRUT_FOIL, naca00xx_contour(.21), 'naca0021')
    return STRUT_POLAR


def struts():
    build_strut_polar()
    return [{'height_blade': y, 'height_hub': y, 'dist_hub': STRUT_HUB_M, 'chord': STRUT_CHORD_M,
             'polar': STRUT_POLAR, 'airfoil': STRUT_FOIL} for y in STRUT_Y_M]


def evaluate_v3(geometry, params, workdir=None, tsrs=TSRS, wind=WIND, with_struts=True, device=None, revolutions=None):
    """v2 evaluation with the support arms modelled as QBlade struts, plus rotor power/torque/rpm per point.
    with_struts=False gives the blades-only number for comparisons with blades-only Fluent (same folder tree)."""
    from aero.performance import rotor_output
    build_polar()
    name = geometry.get('design', {}).get('name', 'design') if isinstance(geometry.get('design'), dict) else 'design'
    work = Path(workdir or ROOT/('cases_v3' if with_struts else 'cases_v3_bladesonly')/name)
    work.mkdir(parents=True, exist_ok=True)
    src = work/'sections.json'
    src.write_text(json.dumps(geometry))
    st = stations(src)
    r_ref = float(geometry['reference_geometry']['radius_m'])
    h = float(geometry['active_blade_height_m'])
    points = {}
    for t in tsrs:
        f = work/f'tsr{t:.2f}'
        if not (f/'history.csv').exists():
            rq.write_case(f, t, speed=wind, dynstall=SETUP['dynstall'], dphi_deg=SETUP['dphi_deg'],
                          revolutions=revolutions or SETUP['revolutions'], panels=SETUP['panels'], stations=st,
                          blades=int(params['blade_count']), polar=POLAR, airfoil=FOIL, rho=RHO, nu=NU,
                          radius_ref=r_ref, two_point=SETUP['two_point'], struts=struts() if with_struts else None)
            status = rq.run_case(f, timeout=7200, device=device)
            (f/'results.txt').unlink(missing_ok=True)
            for sub in ('Polars', 'Airfoils'):
                shutil.rmtree(f/sub, ignore_errors=True)
            if status['returncode'] != 0 or not (f/'history.csv').exists():
                points[str(t)] = {'cp': None, 'periodic': False, 'error': 'qblade failed'}
                continue
        m = rq.window_means(f)
        out = rotor_output(float(m['cp_last3']), t, U=wind, R=r_ref, H=h, rho=RHO)
        points[str(t)] = {'cp': float(m['cp_last3']), 'change': float(m['cp_change']),
                          'periodic': abs(m['cp_change']) <= .01, **ripple(f, t),
                          'power_w': out['power_w'], 'torque_nm': out['torque_nm'], 'rpm': out['rpm']}
    used = [str(t) for t in OBJECTIVE_TSRS if str(t) in points]
    setup = dict(SETUP_V3, struts_modelled=with_struts, revolutions=revolutions or SETUP['revolutions'])
    if len(used) < len(OBJECTIVE_TSRS) or not all(points[t]['periodic'] for t in used):
        return {'objective': float('nan'), 'ripple_dcq': float('nan'), 'valid': False, 'ripple_valid': False,
                'details': {'points': points, 'setup': setup}}
    best = max(used, key=lambda t: points[t]['power_w'])
    return {'objective': float(np.mean([points[t]['cp'] for t in used])),
            'ripple_dcq': float(np.mean([points[t]['ripple_dcq'] for t in used])), 'valid': True,
            'ripple_valid': all(points[t]['ripple_converged'] for t in used),
            'power_w_mean': float(np.mean([points[t]['power_w'] for t in used])),
            'power_w_best': points[best]['power_w'], 'tsr_best': float(best),
            'details': {'points': points, 'setup': setup, 'r_ref_m': r_ref,
                        'label': 'QBlade screen v3 (with arms), unvalidated; power is aerodynamic shaft power at 6 m/s, '
                                 'no generator losses; ripple unvalidated'}}
