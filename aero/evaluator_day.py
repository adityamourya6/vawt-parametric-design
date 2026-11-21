"""One-day evaluator qualification: QBlade configuration sweep on the two measured rotors, and the analysis.

Preregistration: output/rotor_validation/20261121/evaluator_day/PREREGISTRATION.md
Usage:
  python -m aero.evaluator_day sweep <worker> <n_workers>   (set QBLADE_DEVICE per worker)
  python -m aero.evaluator_day analyse
"""
import itertools
import json
import shutil
import sys
from pathlib import Path

import numpy as np

from aero import cheng_benchmark as cb
from aero import rvat_qblade as rq
from aero import weber_benchmark as wb

OUTPUT = Path('output/rotor_validation/20261121/evaluator_day')
DS, TP, ROUTES = ('oye', 'none'), (True, False), ('X', 'H', 'S')
CONFIGS = [(d, t, r) for d, t, r in itertools.product(DS, TP, ROUTES)]
ROTORS = {
    'helical': {'tsrs': cb.TSRS, 'meas': {p['tsr']: p['cp'] for p in cb.REF['measured']}},
    'hrotor': {'tsrs': (.5, .75, 1., 1.25, 1.5), 'meas': {p['tsr']: p['cp'] for p in wb.REF['measured_curve_samples']}},
}


def cname(cfg):
    d, t, r = cfg
    return f"{r}_ds-{d}_2pt-{'on' if t else 'off'}"


def folder(rotor, cfg, tsr, dphi=5.):
    d, t, r = cfg
    if d == 'oye' and t and dphi == 5.:                          # preregistered baselines, reused
        return (cb.OUTPUT/'cases'/f'{r}_tsr{tsr:.3f}') if rotor == 'helical' else (wb.OUTPUT/'cases'/f'{r}_tsr{tsr:.2f}')
    tag = '' if dphi == 5. else f'_dphi{dphi:g}'
    return OUTPUT/'cases'/rotor/f'{cname(cfg)}{tag}_tsr{tsr:.3f}'


def run(rotor, cfg, tsr, dphi=5.):
    d, t, r = cfg
    f = folder(rotor, cfg, tsr, dphi)
    if not (f/'history.csv').exists():
        if rotor == 'helical':
            kw = dict(speed=cb.SPEED, stations=cb.stations(), blades=cb.BLADES, rho=cb.RHO, nu=cb.NU, radius_ref=cb.RADIUS)
        else:
            kw = dict(speed=wb.SPEED, stations=wb.stations(), blades=wb.BLADES, rho=wb.RHO, nu=wb.NU, radius_ref=wb.RADIUS)
        rq.write_case(f, tsr, dynstall=d, dphi_deg=dphi, revolutions=24, panels=20, two_point=t,
                      polar=cb.OUTPUT/'polars'/f'naca0018_{r}.plr', airfoil=cb.OUTPUT/'polars'/'foil.afl', **kw)
        print({'case': f'{rotor}/{f.name}', **rq.run_case(f, timeout=7200)}, flush=True)
        (f/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(f/sub, ignore_errors=True)
    m = rq.window_means(f)
    return {'cp': m['cp_last3'], 'change': m['cp_change'], 'periodic': abs(m['cp_change']) <= .01}


def jobs():
    """Deterministic list (independent of what already exists), so workers partition it identically."""
    return [(rotor, cfg, t) for cfg in CONFIGS if not (cfg[0] == 'oye' and cfg[1])
            for rotor, spec in ROTORS.items() for t in spec['tsrs']]


def sweep(worker, n):
    for i, (rotor, cfg, t) in enumerate(jobs()):
        if i % n == worker:
            run(rotor, cfg, t)


# --- analysis (shared with the DMS family) -------------------------------------------------------------------------

def metrics(rotor, cp):
    """cp: {tsr: value or None}. Returns rms, peak checks per the preregistered gates."""
    meas = ROTORS[rotor]['meas']
    if any(cp[t] is None for t in meas):
        return {'valid': False}
    err = [cp[t]-meas[t] for t in meas]
    peak_t = max(cp, key=cp.get)
    out = {'valid': True, 'rms': float(np.sqrt(np.mean(np.square(err)))), 'model_peak_tsr': peak_t,
           'model_peak_cp': cp[peak_t]}
    if rotor == 'helical':
        out['peak_loc'] = peak_t in (1.46, 1.801, 2.3)
        out['peak_level'] = abs(cp[peak_t]-.1198) <= .04
        out['pass'] = out['peak_loc'] and out['peak_level'] and out['rms'] <= .04
    else:
        out['peak_loc'] = True                       # W1 dropped (measured curve ends at 1.66), preregistered
        out['peak_level'] = abs(max(cp.values())-.222) <= .04
        out['pass'] = out['peak_level'] and out['rms'] <= .04
    return out


def correctability(cpA, rotorA, cpB, rotorB):
    mA, mB = ROTORS[rotorA]['meas'], ROTORS[rotorB]['meas']
    x = np.array([cpA[t] for t in mA]); y = np.array([mA[t] for t in mA])
    s, b = np.polyfit(x, y, 1)
    corr = {t: s*cpB[t]+b for t in cpB}
    m = metrics(rotorB, corr)
    return {'s': float(s), 'b': float(b), 'rms_B': m['rms'], 'peak_loc_B': m['peak_loc'],
            'pass': m['rms'] <= .04 and m['peak_loc']}


def cross_validate(table):
    """table: {config_name: {rotor: {tsr: cp or None}}}. Returns the preregistered direct and correctable verdicts."""
    names = list(table)
    met = {n: {r: metrics(r, table[n][r]) for r in ROTORS} for n in names}
    res = {'metrics': met, 'directions': {}}
    for A, B in (('helical', 'hrotor'), ('hrotor', 'helical')):
        ok = [n for n in names if met[n][A]['valid'] and met[n][B]['valid']]
        selA = min(ok, key=lambda n: met[n][A]['rms'])
        corr = {n: correctability(table[n][A], A, table[n][B], B) for n in ok}
        best_fit = min(ok, key=lambda n: _fit_rms(table[n][A], A))
        res['directions'][f'{A}->{B}'] = {'selected': selA, 'selected_rms_A': met[selA][A]['rms'],
                                          'selected_on_B': met[selA][B], 'direct_pass': met[selA][B]['pass'],
                                          'correctable_selected': best_fit, 'correction': corr[best_fit]}
    d = res['directions']
    res['QUALIFIED_direct'] = all(v['direct_pass'] for v in d.values())
    res['CORRECTABLE'] = all(v['correction']['pass'] for v in d.values())
    return res


def _fit_rms(cp, rotor):
    m = ROTORS[rotor]['meas']
    x = np.array([cp[t] for t in m]); y = np.array([m[t] for t in m])
    s, b = np.polyfit(x, y, 1)
    return float(np.sqrt(np.mean((s*x+b-y)**2)))


def qblade_table():
    table = {}
    for cfg in CONFIGS:
        table[cname(cfg)] = {}
        for rotor, spec in ROTORS.items():
            row = {}
            for t in spec['tsrs']:
                try:
                    r = _read(rotor, cfg, t)
                except FileNotFoundError:
                    r = None
                row[t] = r['cp'] if r and r['periodic'] else None
            table[cname(cfg)][rotor] = row
    return table


def _read(rotor, cfg, t):
    f = folder(rotor, cfg, t)
    if not (f/'history.csv').exists():
        raise FileNotFoundError(f)
    m = rq.window_means(f)
    return {'cp': m['cp_last3'], 'change': m['cp_change'], 'periodic': abs(m['cp_change']) <= .01}


def analyse():
    table = qblade_table()
    res = cross_validate(table)
    res['lowspin_amendment_S'] = lowspin_cv(table)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT/'qblade_table.json').write_text(json.dumps({k: {r: {str(t): v for t, v in row.items()} for r, row in d.items()}
                                                        for k, d in table.items()}, indent=1)+'\n')
    (OUTPUT/'qblade_crossval.json').write_text(json.dumps(res, indent=1, default=str)+'\n')
    return res


LOW = {'helical': (.9, 1.14, 1.251, 1.46), 'hrotor': (.5, .75, 1., 1.25, 1.5)}


def low_gates(rotor, cp):
    meas = ROTORS[rotor]['meas']
    ts = LOW[rotor]
    if any(cp.get(t) is None for t in ts):
        return {'valid': False, 'pass': False}
    err = [cp[t]-meas[t] for t in ts]
    rms = float(np.sqrt(np.mean(np.square(err))))
    s3 = all(cp[b]-cp[a] >= -.01 for a, b in zip(ts, ts[1:]))
    out = {'valid': True, 'rms': rms, 'S1': rms <= .04, 'S2': max(abs(e) for e in err) <= .06, 'S3': s3}
    out['pass'] = out['S1'] and out['S2'] and out['S3']
    return out


def lowspin_cv(table):
    """Amendment S (PREREGISTRATION_LOWSPIN.md): direct and correctable cross-validation on low-spin points."""
    names = [n for n in table if all(low_gates(r, table[n][r])['valid'] for r in ROTORS)]
    res = {'valid_configs': len(names), 'directions': {}}
    if not names:
        res.update(QUALIFIED_lowspin=False, CORRECTABLE_lowspin=False)
        return res
    for A, B in (('helical', 'hrotor'), ('hrotor', 'helical')):
        sel = min(names, key=lambda n: low_gates(A, table[n][A])['rms'])
        fits = {}
        for n in names:
            x = np.array([table[n][A][t] for t in LOW[A]]); y = np.array([ROTORS[A]['meas'][t] for t in LOW[A]])
            s, b = np.polyfit(x, y, 1)
            fits[n] = (float(np.sqrt(np.mean((s*x+b-y)**2))), float(s), float(b))
        physical = [n for n in names if fits[n][1] > 0]
        corr = None
        if physical:
            cn = min(physical, key=lambda n: fits[n][0])
            _, s, b = fits[cn]
            g = low_gates(B, {t: s*table[cn][B][t]+b for t in LOW[B]})
            corr = {'config': cn, 's': s, 'b': b, 'on_B': g, 'pass': g['S1'] and g['S3']}
        res['directions'][f'{A}->{B}'] = {'selected': sel, 'on_A': low_gates(A, table[sel][A]),
                                          'on_B': low_gates(B, table[sel][B]), 'direct_pass': low_gates(B, table[sel][B])['pass'],
                                          'correctable': corr}
    d = res['directions'].values()
    res['QUALIFIED_lowspin'] = all(v['direct_pass'] for v in d)
    res['CORRECTABLE_lowspin'] = all(v['correctable'] and v['correctable']['pass'] for v in d)
    return res


def parse_cname(name):
    r, ds, tp = name.split('_')
    return (ds.split('-')[1], tp.split('-')[1] == 'on', r)


def confirm_jobs():
    """Preregistered finer-time-step confirmation: the configuration(s) selected by each direction, at 2.5 deg."""
    cv = json.loads((OUTPUT/'qblade_crossval.json').read_text())
    names = {d['selected'] for d in cv['directions'].values()}
    return [(rotor, parse_cname(n), t) for n in sorted(names) for rotor, spec in ROTORS.items() for t in spec['tsrs']]


def confirm(worker, n):
    for i, (rotor, cfg, t) in enumerate(confirm_jobs()):
        if i % n == worker:
            run(rotor, cfg, t, dphi=2.5)


def confirm_report():
    cv = json.loads((OUTPUT/'qblade_crossval.json').read_text())
    out = {}
    for rotor, cfg, t in confirm_jobs():
        f5, f25 = folder(rotor, cfg, t), folder(rotor, cfg, t, 2.5)
        a, b = rq.window_means(f5), rq.window_means(f25)
        out.setdefault(cname(cfg), {}).setdefault(rotor, {})[str(t)] = {
            'cp_5deg': a['cp_last3'], 'cp_2p5deg': b['cp_last3'], 'diff': b['cp_last3']-a['cp_last3'],
            'periodic_2p5': abs(b['cp_change']) <= .01}
    for name, d in out.items():
        diffs = [abs(p['diff']) for r in d.values() for p in r.values()]
        d['converged_in_time'] = max(diffs) <= .03
    (OUTPUT/'qblade_timestep_confirm.json').write_text(json.dumps(out, indent=1)+'\n')
    return out


# --- reformulated DMS family -----------------------------------------------------------------------------------------

DMS_CONFIGS = [(th, k, r) for th in ('rf', 'sh') for k in (1, 4) for r in ROUTES]
GEOM = {'helical': dict(U=cb.SPEED, R=cb.RADIUS, c=cb.CHORD, N=cb.BLADES, nu=cb.NU),
        'hrotor': dict(U=wb.SPEED, R=wb.RADIUS, c=wb.CHORD, N=wb.BLADES, nu=wb.NU)}


def dms_tables():
    """Strict table (preregistered: any unsolved tube or negative wake fails the point) and a labelled post-hoc
    lenient table that exempts up to two unsolved edge tubes (|cos phi| near 0, where the tube width vanishes)."""
    from aero import dmst_sh as d
    from aero.qblade_reference import QBladePolar
    pol = {r: QBladePolar(cb.OUTPUT/'polars'/f'naca0018_{r}.plr', re_interpolation='log') for r in ROUTES}
    strict, lenient, detail = {}, {}, {}
    for th, k, r in DMS_CONFIGS:
        name = f'DMS_{th}_k{k}_{r}'
        strict[name], lenient[name], detail[name] = {}, {}, {}
        for rotor, spec in ROTORS.items():
            s_row, l_row, det = {}, {}, {}
            for t in spec['tsrs']:
                g = GEOM[rotor]
                out = d.power_coefficient(pol[r], t, g['U'], g['R'], g['c'], g['N'], g['nu'], theory=th, kappa=k)
                cp, bad_wake = float(out['cp']), out['negative_wake_tubes'] > 0
                s_row[t] = cp if out['unsolved_tubes'] == 0 and not bad_wake else None
                l_row[t] = cp if out['unsolved_tubes'] <= 2 and not bad_wake else None
                det[str(t)] = {'cp': cp, 'unsolved_tubes': out['unsolved_tubes'], 'negative_wake_tubes': out['negative_wake_tubes']}
            strict[name][rotor], lenient[name][rotor], detail[name][rotor] = s_row, l_row, det
    return strict, lenient, detail


def _safe_cv(table):
    try:
        return cross_validate(table)
    except ValueError as error:            # no configuration valid on both rotors
        return {'error': str(error), 'QUALIFIED_direct': False, 'CORRECTABLE': False}


def analyse_dms():
    strict, lenient, detail = dms_tables()
    res = {'strict_preregistered': _safe_cv(strict), 'lenient_post_hoc': _safe_cv(lenient)}
    ser = lambda tab: {k: {r: {str(t): v for t, v in row.items()} for r, row in d.items()} for k, d in tab.items()}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT/'dms_table.json').write_text(json.dumps({'strict': ser(strict), 'lenient': ser(lenient), 'detail': detail}, indent=1)+'\n')
    (OUTPUT/'dms_crossval.json').write_text(json.dumps(res, indent=1, default=str)+'\n')
    return res


if __name__ == '__main__':
    if sys.argv[1] == 'dms':
        r = analyse_dms()
        print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'metrics'} for k, v in r.items()}, indent=1, default=str))
    elif sys.argv[1] == 'confirm':
        confirm(int(sys.argv[2]), int(sys.argv[3]))
    elif sys.argv[1] == 'confirm_report':
        print(json.dumps(confirm_report(), indent=1))
    elif sys.argv[1] == 'sweep':
        sweep(int(sys.argv[2]), int(sys.argv[3]))
    elif sys.argv[1] == 'analyse':
        r = analyse()
        print(json.dumps({k: v for k, v in r.items() if k != 'metrics'}, indent=1, default=str))
