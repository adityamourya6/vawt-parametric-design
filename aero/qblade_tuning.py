"""QBlade high-TSR tuning test on the measured Cheng helical rotor (preregistration:
output/rotor_validation/20261123/qblade_tuning/PREREGISTRATION.md, written before any of these runs).

Base: the screen setting (2-point correction off, OYE TF 8, 5 deg, 24 revolutions, 20 panels) with the Cheng benchmark
geometry and Sheldahl NACA 0018 polar (aero/qblade_calibration.py). One setting changed per variant.
Stage 1: TSR 1.801 and 2.300 (measured Cp 0.120 and 0.040). Stage 2 only for variants that pass stage 1.
Usage: python -m aero.qblade_tuning [device]
"""
import json
import shutil
import sys
from pathlib import Path

from aero import cheng_benchmark as cb
from aero import qblade_calibration as qc
from aero import rvat_qblade as rq

OUT = Path('output/rotor_validation/20261123/qblade_tuning')
BASE = {'two_point': False, 'tf_oye': 8, 'vortex_viscosity': 800, 'wake_core': 0.05, 'bound_core': 1.0, 'panels': 20}
VARIANTS = {'base': {},
            'gamma_iter_500': {'gamma_iterations': 500},
            'gamma_iter_500_relax_0.2': {'gamma_iterations': 500, 'gamma_relaxation': 0.2},
            'panels_40': {'panels': 40},
            'vortex_strain_on': {'vortex_strain': 1},
            'near_wake_2': {'near_wake': 2.0},
            'first_wake_row_0.5': {'first_wake_row': '0.50'},
            'wake_relaxation_0.5': {'wake_relaxation': '0.50'}}
STAGE1, STAGE2 = (1.801, 2.3), (0.9, 1.14, 1.251, 1.46)
TOL1, TOL2 = .04, .02


def run(name, tsr, device):
    folder = OUT/'cases'/f'{name}_tsr{tsr:.3f}'
    res = folder/'result.json'
    if res.exists():
        return json.loads(res.read_text())
    if name == 'base':                                   # reuse the calibration's identical screen-setting cases
        old = qc.folder_of({'two_point': False}, tsr, 5.)/'result.json'
        if old.exists():
            r = json.loads(old.read_text()); r['reused_from'] = str(old)
            folder.mkdir(parents=True, exist_ok=True); res.write_text(json.dumps(r, indent=1)+'\n')
            return r
    c = {**BASE, **VARIANTS[name]}
    panels = c.pop('panels')
    rq.write_case(folder, tsr, speed=cb.SPEED, dynstall='oye', dphi_deg=5., revolutions=24, panels=panels,
                  stations=cb.stations(), blades=cb.BLADES, polar=qc.POLAR, airfoil=qc.FOIL, rho=cb.RHO, nu=cb.NU,
                  radius_ref=cb.RADIUS, **c)
    info = rq.run_case(folder, timeout=4*3600, device=device)
    try:
        m = rq.window_means(folder); m.update(periodic=abs(m['cp_change']) <= .01, ok=True)
    except Exception as e:
        m = {'ok': False, 'error': f'{type(e).__name__}: {e}'[:300], 'periodic': False, 'cp_last3': None}
    m.update(info, variant=name, tsr=tsr, measured=qc.MEAS[round(tsr, 3)])
    for sub in ('Polars', 'Airfoils'):
        shutil.rmtree(folder/sub, ignore_errors=True)
    (folder/'results.txt').unlink(missing_ok=True)
    res.write_text(json.dumps(m, indent=1)+'\n')
    print(json.dumps({'case': folder.name, 'cp': m.get('cp_last3'), 'measured': m['measured'], 'periodic': m['periodic'],
                      'wall_min': round(info['wall_s']/60, 1)}), flush=True)
    return m


def err(r):
    return None if r.get('cp_last3') is None else r['cp_last3']-r['measured']


def main(device=1):
    OUT.mkdir(parents=True, exist_ok=True)
    rep = {'stage1': {}, 'stage2': {}}
    for name in VARIANTS:
        pts = {str(t): run(name, t, device) for t in STAGE1}
        ok = all(p['periodic'] and abs(err(p)) <= TOL1 for p in pts.values())
        rep['stage1'][name] = {'errors': {t: err(p) for t, p in pts.items()},
                               'periodic': all(p['periodic'] for p in pts.values()), 'pass': ok}
        (OUT/'results.json').write_text(json.dumps(rep, indent=1)+'\n')
    passed = [n for n, v in rep['stage1'].items() if v['pass'] and n != 'base']
    if passed:
        base = {str(t): run('base', t, device) for t in STAGE2}
        for name in passed:
            pts = {str(t): run(name, t, device) for t in STAGE2}
            worse = {t: abs(err(pts[t]))-abs(err(base[t])) for t in pts}
            rep['stage2'][name] = {'errors': {t: err(p) for t, p in pts.items()}, 'base_errors': {t: err(p) for t, p in base.items()},
                                   'max_worsening': max(worse.values()), 'pass': max(worse.values()) <= TOL2}
    rep['verdict'] = ([n for n, v in rep['stage2'].items() if v['pass']] or 'no variant passes')
    (OUT/'results.json').write_text(json.dumps(rep, indent=1)+'\n')
    print(json.dumps(rep, indent=1), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
