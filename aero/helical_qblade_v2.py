"""Corrected-representation 3D QBlade retest of the helical rotor.

Preregistration: output/helical_qblade/20261121/PREREGISTRATION.md
Usage: python -m aero.helical_qblade_v2 polars | run | evaluate
"""
import json
import shutil
import sys
from pathlib import Path

from aero import rvat_qblade as rq
from aero import profile_polars as pp

SOURCE = Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json')
OUTPUT = Path('output/helical_qblade/20261121')
ORDER_POLARS = Path('output/ordering_test/20261121/polars/hybrid/doe1105base')   # station 8, same method
WIND, RHO, NU = 6., 1.225, 1.5e-5
R_REF = .134
TSRS = (1.0, 1.5, 2.0, 2.5)
REVS = 24
GROUPS = {0: range(0, 5), 8: range(5, 12), 16: range(12, 17)}


def polar_folder(station):
    return ORDER_POLARS if station == 8 else OUTPUT/'polars'/f's{station}'


def build_polars():
    out = {}
    import time
    for s in (0, 16):
        f = polar_folder(s)
        if not (f/'coverage.json').exists():
            pp.build_hybrid_polar(s, f, source=SOURCE)
    while not (polar_folder(8)/'coverage.json').exists():   # built by the ordering-test job
        time.sleep(60)
    for s in GROUPS:
        out[s] = json.loads((polar_folder(s)/'coverage.json').read_text())
    return out


def stations():
    rows, prev, base = [], None, None
    for s in range(17):
        u = pp.unwrap(s, source=SOURCE)
        lead = u['qc_lead_deg']
        if prev is not None:
            lead += 360*round((prev-lead)/360)
        prev = lead
        base = lead if base is None else base
        group = next(g for g, r in GROUPS.items() if s in r)
        cov = json.loads((polar_folder(group)/'coverage.json').read_text())
        polar = (polar_folder(group)/cov['polar_file'], polar_folder(group)/'foil.afl')
        rows.append((u['height_m'], u['chord_m'], u['qc_radius_m'], u['twist_le_out_deg'], lead-base, .25, polar))
    return rows


def case_folder(tsr, dphi=5., panels=20, two_point=False):
    tag = '' if (dphi, panels, two_point) == (5., 20, False) else f'_d{dphi:g}_p{panels}' + ('_2pt' if two_point else '')
    return OUTPUT/'cases'/f'tsr{tsr:.1f}{tag}'


def run(tsr, dphi=5., panels=20, two_point=False):
    folder = case_folder(tsr, dphi, panels, two_point)
    if not (folder/'history.csv').exists():
        rq.write_case(folder, tsr, speed=WIND, dynstall='oye', dphi_deg=dphi, revolutions=REVS, panels=panels,
                      stations=stations(), blades=3, rho=RHO, nu=NU, radius_ref=R_REF, two_point=two_point)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    return rq.window_means(folder)


def evaluate(run_checks=False):
    primary = {t: run(t) if run_checks else rq.window_means(case_folder(t)) for t in TSRS}
    peak = max(primary, key=lambda t: primary[t]['cp_last3'])
    if run_checks:
        for kw in ({'dphi': 2.5}, {'panels': 40}, {'two_point': True}):
            run(peak, **kw)
    fine = rq.window_means(case_folder(peak, dphi=2.5))
    dense = rq.window_means(case_folder(peak, panels=40))
    twopt = rq.window_means(case_folder(peak, two_point=True))
    base = primary[peak]['cp_last3']
    gates = {'F2_complete_periodic': all(abs(v['cp_change']) <= .01 for v in primary.values()),
             'F3_step': abs(fine['cp_last3']-base) <= .02, 'F3_panels': abs(dense['cp_last3']-base) <= .02,
             'F4_below_betz': all(v['cp_last3'] < 16/27 for v in primary.values()),
             'F4_gamma_below_cap': all(v['max_gamma_iterations'] < 100 for v in primary.values())}
    gates['all_pass'] = all(gates.values())
    result = {'study': 'helical_qblade_corrected_v1', 'preregistration': 'PREREGISTRATION.md', 'primary': primary,
              'peak_tsr': peak, 'refinement': {'base': base, 'dphi_2p5': fine['cp_last3'], 'panels_40': dense['cp_last3'],
                                               'two_point_on_info': twopt['cp_last3']},
              'original_representation_info': json.loads(Path('output/helical_qblade/20261120/results.json').read_text())['primary_le_out'],
              'gates': gates}
    (OUTPUT/'results.json').write_text(json.dumps(result, indent=1)+'\n')
    return result


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'polars':
        print(json.dumps({s: c['tables'] for s, c in build_polars().items()}, indent=1))
    elif cmd == 'run':
        print(json.dumps(evaluate(run_checks=True)['gates'], indent=1))
