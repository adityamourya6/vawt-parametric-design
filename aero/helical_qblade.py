"""Feasibility of the QBlade LLFVW route on the accepted helical CAD rotor.

Geometry comes from the accepted horizontal-strip export (17 stations). The
recovered profiles have no qualified polars, so a declared NACA 0021 surrogate
is used: this measures numerical behaviour at the real solidity, not power.
Preregistration: output/helical_qblade/20261120/PREREGISTRATION.md
"""
import json
import math
import shutil
import sys
from pathlib import Path

from aero import rvat_qblade as rq

SOURCE = Path('output/aero_foundation/20261109/accepted_sections/doe1105base.json')
OUTPUT = Path('output/helical_qblade/20261120')
AIR = {'rho': 1.225, 'nu': 1.5e-5}
WIND = 6.  # provisional, feasibility only (no approved operating wind)
TSRS = (1.0, 1.5, 2.0, 2.5, 3.0)
REVS = 24


def _profile_thickness(coords):
    """Max thickness / chord of a unit-chord contour (LE (0,0), TE (1,0)), sampled at x stations."""
    pts = [tuple(p) for p in coords]
    best = 0.
    for i in range(1, 100):
        x = i/100
        ys = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]+pts[:1]):
            if (x1-x)*(x2-x) <= 0 and x1 != x2:
                ys.append(y1+(y2-y1)*(x-x1)/(x2-x1))
        if len(ys) >= 2:
            best = max(best, max(ys)-min(ys))
    return best


def stations(twist_sign=1.):
    """(height, chord, radius, twist, circ, p_axis) at the quarter chord of each horizontal section.

    twist: angle of the LE->TE chord from the motion tangent, positive = LE outward
    (QBlade positive-twist convention). circ: unwrapped azimuth relative to the
    bottom station; the helix hand is immaterial for uniform inflow without ground.
    """
    data = json.loads(SOURCE.read_text())
    out, rows = [], []
    az0 = None
    for st in data['stations']:
        q, c = st['quarter_chord_m'], st['strip_frame']['chord']
        r = st['quarter_chord_radius_m']
        radial = (q[0]/r, q[2]/r)
        motion = (radial[1], -radial[0])  # approved rounded-edge-first motion (policy sign -1)
        ang = math.degrees(math.atan2(c[0]*radial[0]+c[2]*radial[1], c[0]*motion[0]+c[2]*motion[1]))
        # LE->TE points backward along -motion; pitch is its deviation, LE outward if TE radial < 0.
        pitch = ang+180. if ang < 0 else ang-180.
        az = math.degrees(st['quarter_chord_azimuth_rad'])
        az0 = az if az0 is None else az0
        out.append((st['height_m'], st['shape']['chord_m'], r, twist_sign*pitch, az0-az, .25))
        rows.append({'height_m': st['height_m'], 'chord_m': st['shape']['chord_m'], 'radius_qc_m': r,
                     'pitch_le_out_deg': pitch, 'circ_deg': az0-az,
                     'thickness_to_chord': _profile_thickness(st['shape']['coordinates'])})
    return out, rows, data['reference_geometry']['radius_m'], data['blade_count']


def case_folder(tag, tsr, dphi=5., panels=20):
    extra = '' if (dphi, panels) == (5., 20) else f'_d{dphi:g}_p{panels}'
    return OUTPUT/'cases'/f'{tag}_tsr{tsr:.1f}{extra}'


def run(tag, tsr, twist_sign=1., dphi=5., panels=20):
    folder = case_folder(tag, tsr, dphi, panels)
    if not (folder/'history.csv').exists():
        st, _, r_ref, blades = stations(twist_sign)
        rq.write_case(folder, tsr, speed=WIND, dynstall='oye', dphi_deg=dphi, revolutions=REVS, panels=panels,
                      stations=st, blades=blades, rho=AIR['rho'], nu=AIR['nu'], radius_ref=r_ref)
        print({'case': folder.name, **rq.run_case(folder)}, flush=True)
        (folder/'results.txt').unlink(missing_ok=True)
        for sub in ('Polars', 'Airfoils'):
            shutil.rmtree(folder/sub, ignore_errors=True)
    return rq.window_means(folder)


def campaign():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    _, rows, r_ref, blades = stations()
    (OUTPUT/'stations.json').write_text(json.dumps({'source': str(SOURCE), 'reference_radius_m': r_ref,
                                                    'blade_count': blades, 'stations': rows}, indent=1)+'\n')
    for tsr in TSRS:
        run('oye', tsr)
    for tsr in TSRS:
        run('oye_toein', tsr, twist_sign=-1.)
    evaluate(check_only=True)


def evaluate(check_only=False):
    primary = {t: rq.window_means(case_folder('oye', t)) for t in TSRS}
    peak_tsr = max(primary, key=lambda t: primary[t]['cp_last3'])
    if check_only:
        run('oye', peak_tsr, dphi=2.5)
        run('oye', peak_tsr, panels=40)
    fine = rq.window_means(case_folder('oye', peak_tsr, 2.5, 20))
    dense = rq.window_means(case_folder('oye', peak_tsr, 5., 40))
    base = primary[peak_tsr]['cp_last3']
    toein = {t: rq.window_means(case_folder('oye_toein', t)) for t in TSRS}
    gates = {
        'f2_all_complete_and_periodic': all(abs(v['cp_change']) <= .01 for v in primary.values()),
        'f3_step_refinement_le_0p02': abs(fine['cp_last3']-base) <= .02,
        'f3_panel_refinement_le_0p02': abs(dense['cp_last3']-base) <= .02,
        'f4_below_betz': all(v['cp_last3'] < 16/27 for v in primary.values()),
        'f4_gamma_iterations_below_cap': all(v['max_gamma_iterations'] < 100 for v in primary.values())}
    gates['all_feasibility_gates_pass'] = all(gates.values())
    result = {'study': 'helical_qblade_feasibility_v1', 'preregistration': 'PREREGISTRATION.md',
              'wind_m_s_provisional': WIND, 'air': AIR, 'revolutions': REVS, 'polar_surrogate': rq.POLAR.name,
              'primary_le_out': primary, 'sensitivity_le_in': toein, 'peak_tsr': peak_tsr,
              'refinement': {'base': base, 'dphi_2p5': fine['cp_last3'], 'panels_40': dense['cp_last3']},
              'gates': gates}
    (OUTPUT/'results.json').write_text(json.dumps(result, indent=1)+'\n')
    return result


def plot(result):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8))
    for ax, key, label, color in ((axes[0], 'primary_le_out', 'Exported pitch (LE outward, primary)', 'C0'),
                                  (axes[1], 'sensitivity_le_in', 'Twist sign flipped (LE inward)', 'C3')):
        pts = result[key]
        ax.plot([float(t) for t in pts], [v['cp_last3'] for v in pts.values()], '-o', color=color, ms=4)
        ax.axhline(0, color='k', lw=.6)
        ax.set_title(label, fontsize=9); ax.set_xlabel('TSR (R_ref = 0.134 m)'); ax.grid(alpha=.3)
    axes[0].set_ylabel('Cp, blade-only, NACA0021 surrogate polar')
    p = result['peak_tsr']; ref = result['refinement']
    axes[0].plot([float(p)]*2, [ref['dphi_2p5'], ref['panels_40']], 'x', color='k', label='2.5 deg step / 40 panels')
    axes[0].legend(fontsize=7)
    fig.suptitle('Helical doe1105base in QBlade LLFVW + OYE at provisional 6 m/s: feasibility only, not performance', fontsize=9)
    fig.tight_layout(); fig.savefig(OUTPUT/'cp_feasibility.png', dpi=140); plt.close(fig)


if __name__ == '__main__':
    if sys.argv[1:] == ['plot']:
        plot(json.loads((OUTPUT/'results.json').read_text()))
    import sys
    if sys.argv[1:] == ['stations']:
        st, rows, r_ref, n = stations()
        print('reference radius', r_ref, 'blades', n)
        for row in rows:
            print({k: round(v, 4) for k, v in row.items()})
    elif sys.argv[1:] == ['campaign']:
        campaign()
