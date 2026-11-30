"""Multi-design ordering test: does a fast evaluator rank actual helical designs like 2D CFD does?

Preregistration: output/ordering_test/20261121/PREREGISTRATION.md
Reference: SU2 2D URANS on each design's exact mid-height CAD section at its 6 m/s operating Reynolds
number. TSR and Cp use each design's outer swept radius R_ref, as the design study does.
Usage: python -m aero.ordering_test prepare | run | polars | qblade | evaluate
"""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from aero import su2_rotor2d as s2
from aero.su2_rotor_campaign import history_steps

SECTIONS = Path('output/aero_foundation/20261109/accepted_sections')
OUTPUT = Path('output/ordering_test/20261121')
DESIGNS = ('doe1105base', 'doe1105c02', 'doe1105c03', 'doe1105c05', 'doe1105c08')
TSRS = (1.5, 2.0)
STATION = 8
WIND, NU = 6., 1.5e-5
REVS = 16   # amendment R (was 10)


def geometry(design):
    source = SECTIONS/f'{design}.json'
    data = json.loads(source.read_text())
    fn, r_qc, info = s2.cad_section_shapes(source, STATION)
    c = info['chord_m']
    return {'source': source, 'shape_fn': fn, 'r_qc_chords': r_qc, 'chord_m': c,
            'r_ref_m': data['reference_geometry']['radius_m'], 'r_ref_chords': data['reference_geometry']['radius_m']/c,
            'info': info}


RE_CHECK = 3.6e5   # Reynolds-robustness cases of the reference ordering (TSR 1.5 only)


def case_spec(design, tsr_ref, reynolds=None):
    g = geometry(design)
    omega = tsr_ref*WIND/g['r_ref_m']
    reynolds = reynolds or omega*g['info']['qc_radius_m']*g['chord_m']/NU  # omega * r_qc * c / nu
    tsr_qc = tsr_ref*g['r_qc_chords']/g['r_ref_chords']             # same omega, TSR on the qc radius
    return {'design': design, 'tsr_ref': tsr_ref, 'tsr_qc': tsr_qc, 'reynolds_omegaRc': reynolds,
            'r_qc_chords': g['r_qc_chords'], 'r_ref_chords': g['r_ref_chords'],
            'cp_ref_factor': g['r_qc_chords']/g['r_ref_chords']}   # Cp_ref = Cp_qc * r_qc / r_ref


def name(design, tsr, reynolds=None):
    return f'{design}_tsr{tsr:.1f}'+('' if reynolds is None else f'_re{int(reynolds)}')


def all_keys():
    return [(d, t, None) for d in DESIGNS for t in TSRS]+[(d, 1.5, RE_CHECK) for d in DESIGNS]


def mesh(design):
    folder = OUTPUT/'meshes'/design
    if not (folder/'mesh.su2').exists():
        g = geometry(design)
        rep = s2.build_mesh(folder, g['r_qc_chords'], None, shape_fn=g['shape_fn'])
        rep.update({'cad_section': g['info'], 'pitch_le_out_deg': None})
        (folder/'mesh_report.json').write_text(json.dumps(rep, indent=1)+'\n')
    return folder


def prepare_all():
    out = {}
    for d in DESIGNS:
        rep = json.loads((mesh(d)/'mesh_report.json').read_text())
        out[d] = {'cells': rep['cells'], 'min_scaled_jacobian': rep['min_scaled_jacobian'],
                  'chord_over_radius': rep['chord_over_radius'],
                  'cases': {t: case_spec(d, t) for t in TSRS}}
    (OUTPUT/'cases_plan.json').write_text(json.dumps(out, indent=1, default=str)+'\n')
    return out


def run_one(key, threads=8):
    design, tsr, reynolds = key
    folder = OUTPUT/'cases'/name(design, tsr, reynolds)
    if (folder/'done.json').exists():
        return
    spec = case_spec(design, tsr, reynolds)
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(mesh(design)/'mesh.su2', folder/'mesh.su2')
    case = s2.write_config(folder, spec['r_qc_chords'], spec['tsr_qc'], spec['reynolds_omegaRc'],
                           dphi_deg=2., revolutions=REVS, inner_iter=20, cfl=100.)
    case.update({'spec': spec})
    (folder/'case.json').write_text(json.dumps(case, indent=1)+'\n')
    status = s2.run(folder, threads=threads)
    status['history_steps'], status['expected_steps'] = history_steps(folder), case['steps']
    ok = status['returncode'] == 0 and status['history_steps'] == status['expected_steps']
    for f in folder.glob('restart_flow_*.dat'):
        f.unlink()
    (folder/'mesh.su2').unlink(missing_ok=True)
    (folder/('done.json' if ok else 'failed.json')).write_text(json.dumps(status, indent=1)+'\n')
    print({'case': folder.name, 'ok': ok, **status}, flush=True)


def run_all(workers=2):
    for d in DESIGNS:      # Gmsh only in the main thread
        mesh(d)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run_one, all_keys()))


SEPARABLE = .02


def concordance(ref, test, tol=SEPARABLE):
    """Share of reference-separable pairs ordered the same way by test; None if no separable pairs."""
    keys = list(ref)
    pairs = [(a, b) for i, a in enumerate(keys) for b in keys[i+1:] if abs(ref[a]-ref[b]) > tol]
    if not pairs:
        return None, 0
    same = sum((ref[a]-ref[b])*(test[a]-test[b]) > 0 for a, b in pairs)
    return same/len(pairs), len(pairs)


def best_ok(ref, test, tol=SEPARABLE):
    best_ref = max(ref, key=ref.get)
    tied = {d for d in ref if ref[best_ref]-ref[d] <= tol}
    return max(test, key=test.get) in tied


def su2_cp(design, tsr, reynolds=None):
    """Cp on the design's outer radius from a completed SU2 case, or None."""
    from aero.su2_rotor_campaign import history_steps
    folder = OUTPUT/'cases'/name(design, tsr, reynolds)
    done = folder/'done.json'
    if not done.exists() or json.loads(done.read_text()).get('returncode') != 0:
        return None
    case = json.loads((folder/'case.json').read_text())
    if history_steps(folder) != case['steps']:
        return None
    p = s2.power_coefficient(folder, revolutions=3)
    f = case['spec']['cp_ref_factor']
    return {'cp': p['cp_last']*f, 'change': (p['cp_last']-p['cp_prev'])*f}


def target_geometry_numerics():
    """Amendment R: main-study numerics on the c/R ~0.8 geometry class (N2, N4, target/design periodicity)."""
    from aero import su2_rotor_campaign as camp
    names = ['target_tsr1.0', 'target_tsr1.5', 'target_tsr2.0', 'target_tsr1.5_dphi1', 'target_tsr1.5_fine',
             'target_tsr1.5_inner40'] + list(camp.DESIGN_CASES)
    cp = {n: camp.cfd_cp(n) for n in names}
    if not all(cp[n] and cp[n]['complete'] for n in names):
        return {'pass': None, 'reason': 'main-study c/R 0.8 cases not all complete'}
    base = cp['target_tsr1.5']['cp_last']
    a, b = camp.last_rev_cp('target_tsr1.5'), camp.last_rev_cp('target_tsr1.5_inner40')
    rms, p2p = float(np.sqrt(np.mean((a-b)**2))), float(a.max()-a.min())
    periodic = [n for n in names if n.startswith(('target_tsr1.0', 'design_')) or n in ('target_tsr1.5', 'target_tsr2.0')]
    out = {'N2_dphi1': abs(cp['target_tsr1.5_dphi1']['cp_last']-base) <= .02,
           'N2_fine_mesh': abs(cp['target_tsr1.5_fine']['cp_last']-base) <= .02,
           'N4_inner_mean': abs(cp['target_tsr1.5_inner40']['cp_last']-base) <= .01,
           'N4_inner_azimuthal_rms': rms <= .1*p2p,
           'periodic_target_and_design': all(abs(cp[n]['cp_last']-cp[n]['cp_prev']) <= .01 for n in periodic)}
    out['pass'] = all(out.values())
    return out


def evaluate():
    rows, gates = {}, {}
    for d in DESIGNS:
        rows[d] = {f'su2_tsr{t}': su2_cp(d, t) for t in TSRS}
        rows[d]['su2_re_check'] = su2_cp(d, 1.5, RE_CHECK)
        for route in ROUTES:
            for t in TSRS:
                f = OUTPUT/'qblade'/route/name(d, t)/'summary.json'
                s = json.loads(f.read_text()) if f.exists() else None
                rows[d][f'{route}_tsr{t}'] = s and {'cp': s['cp2d_last3'], 'change': s['cp2d_change']}
    su2_all = [rows[d][k] for d in DESIGNS for k in [f'su2_tsr{t}' for t in TSRS]+['su2_re_check']]
    gates['R1_reference_complete_periodic'] = all(x is not None and abs(x['change']) <= .01 for x in su2_all)
    if all(x is not None for x in su2_all):
        ref = {d: max(rows[d][f'su2_tsr{t}']['cp'] for t in TSRS) for d in DESIGNS}
        op15 = {d: rows[d]['su2_tsr1.5']['cp'] for d in DESIGNS}
        hi15 = {d: rows[d]['su2_re_check']['cp'] for d in DESIGNS}
        c, n = concordance(op15, hi15)
        gates['R2_reference_re_robust'] = c is not None and c >= .8
        gates['R2_values'] = {'concordance': c, 'separable_pairs': n}
        gates['R3_target_geometry_numerics'] = r3 = target_geometry_numerics()
        gates['reference_cp_star'] = ref
        gates['reference_order'] = sorted(ref, key=ref.get, reverse=True)
        valid = gates['R1_reference_complete_periodic'] and gates['R2_reference_re_robust'] and r3['pass'] is True
        for route in ROUTES:
            ev = json.loads((OUTPUT/'polars'/'evaluability.json').read_text())
            r = {'O0_all_evaluable': all(ev[d][route]['evaluable'] for d in DESIGNS)}
            runs = [rows[d][f'{route}_tsr{t}'] for d in DESIGNS for t in TSRS]
            if all(x is not None for x in runs):
                test = {d: max(rows[d][f'{route}_tsr{t}']['cp'] for t in TSRS) for d in DESIGNS}
                c, n = concordance(ref, test)
                r.update({'cp_star': test, 'order': sorted(test, key=test.get, reverse=True),
                          'O1_best_ok': best_ok(ref, test), 'O2_concordance': c, 'O2_separable_pairs': n,
                          'O2_pass': c is not None and c >= .8,
                          'qblade_periodic': all(abs(x['change']) <= .01 for x in runs)})
                ok = r['O0_all_evaluable'] and r['O1_best_ok'] and r['O2_pass']
                r['verdict'] = ('inconclusive_reference' if not valid else
                                'inconclusive_no_separable_pairs' if c is None else 'pass' if ok else 'fail')
            gates[route] = r
    result = {'study': 'ordering_test_v1', 'preregistration': ['PREREGISTRATION.md', 'PREREGISTRATION_H.md', 'PREREGISTRATION_H2.md',
                                                            'PREREGISTRATION_R.md'],
              'cases': rows, 'gates': gates}
    (OUTPUT/'results.json').write_text(json.dumps(result, indent=1, default=str)+'\n')
    return result


ROUTES = ('unwrapped', 'hybrid', 'hybrid15')   # PREREGISTRATION.md, _H.md (primary), _H2.md (thickness-matched stall)


def polar_dir(design, route):
    return OUTPUT/'polars'/route/design


def build_polars(design):
    from aero import profile_polars as pp
    source = SECTIONS/f'{design}.json'
    out = {}
    if not (polar_dir(design, 'unwrapped')/'coverage.json').exists():
        pp.build_unwrapped_polar(STATION, polar_dir(design, 'unwrapped'), cd_max=2.0, source=source)
    if not (polar_dir(design, 'hybrid')/'coverage.json').exists():
        pp.build_hybrid_polar(STATION, polar_dir(design, 'hybrid'), source=source)
    if not (polar_dir(design, 'hybrid15')/'coverage.json').exists():
        src = polar_dir(design, 'hybrid')/'xfoil'      # identical XFOIL inputs: copy so the cache is reused
        if src.exists() and not (polar_dir(design, 'hybrid15')/'xfoil').exists():
            shutil.copytree(src, polar_dir(design, 'hybrid15')/'xfoil')
        pp.build_hybrid_polar(STATION, polar_dir(design, 'hybrid15'), source=source, stall_source='NACA_0015')
    for route in ROUTES:
        cov = json.loads((polar_dir(design, route)/'coverage.json').read_text())
        qual = [re for re, t in cov['tables'].items() if t['used'] and int(re) <= 100000]
        out[route] = {'polar_file': cov['polar_file'], 'qualifying_low_re_tables': qual, 'evaluable': len(qual) >= 2}
    return out


def run_qblade(design, tsr, route):
    """QBlade 2D-equivalent matched to the SU2 ordering case (same omega, U, Re, Cp reference)."""
    from aero import rvat_qblade as rq
    from aero import qblade_2d_equivalent as q2
    folder = OUTPUT/'qblade'/route/name(design, tsr)
    if (folder/'summary.json').exists():
        return json.loads((folder/'summary.json').read_text())
    spec, g = case_spec(design, tsr), geometry(design)
    cov = json.loads((polar_dir(design, route)/'coverage.json').read_text())
    if not cov['polar_file']:
        return None
    pl, c_h = cov['placement'], g['chord_m']
    chord, arm, twist = pl['chord_m']/c_h, pl['qc_radius_m']/c_h, pl['twist_le_out_deg']
    speed = spec['reynolds_omegaRc']*q2.NU*g['r_ref_chords']/(tsr*g['r_qc_chords'])
    stations = [(z, chord, arm, twist, 0., .25) for z in (0., q2.ASPECT)]
    case = rq.write_case(folder, tsr, speed=speed, dynstall='oye', dphi_deg=5., revolutions=q2.REVS, panels=q2.PANELS,
                         stations=stations, blades=3, rho=q2.RHO, nu=q2.NU, radius_ref=g['r_ref_chords'],
                         store_blade=True, polar=polar_dir(design, route)/cov['polar_file'],
                         airfoil=polar_dir(design, route)/'foil.afl', two_point=False)
    status = rq.run_case(folder, timeout=7200)
    summary = {'design': design, 'tsr_ref': tsr, 'route': route, 'status': status,
               **q2.analyse(folder, case, g['r_ref_chords'], arm)}
    (folder/'summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    (folder/'results.txt').unlink(missing_ok=True)
    for sub in ('Polars', 'Airfoils'):
        shutil.rmtree(folder/sub, ignore_errors=True)
    print(json.dumps({k: summary[k] for k in ('design', 'tsr_ref', 'route', 'cp2d_last3', 'cp2d_change', 'torque_consistency')}), flush=True)
    return summary


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'polars':
        res = {d: build_polars(d) for d in DESIGNS}
        (OUTPUT/'polars'/'evaluability.json').write_text(json.dumps(res, indent=1)+'\n')
        print(json.dumps(res, indent=1))
    elif cmd == 'qblade':
        for route in (sys.argv[2:] or ROUTES):
            for d in DESIGNS:
                for t in TSRS:
                    run_qblade(d, t, route)
    elif cmd == 'prepare':
        print(json.dumps(prepare_all(), indent=1, default=str))
    elif cmd == 'run':
        run_all()
    elif cmd == 'evaluate':
        print(json.dumps(evaluate()['gates'], indent=1, default=str))
