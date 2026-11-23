"""Numerical check of every equation in docs/parametric_cad_explained.html against the production code.

Reimplements the CAD law as one explicit matrix chain and compares it with SmoothSections (the law used by
aero/geometry.py and the direct-G1 surface builder). Writes output/parametric_explained/check.json.
Usage: python tools/explain_parametric_check.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import BSpline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from helical_design import derived                                     # noqa: E402
from helical_sections import align_profiles, compatible_segments       # noqa: E402
from helical_smooth_sections import SmoothSections                     # noqa: E402
from helical_thickness import chord_frame, deform_profiles, thickness_metrics, arc_as_nurbs  # noqa: E402
from profile_placement import extract_profiles, frame                  # noqa: E402

OUT = ROOT/'output/parametric_explained'


def design(p, name='check'):
    return {'schema_version': 1, 'name': name, 'height_mm': 410., 'top_global_angle_deg': 75.,
            'outer_radius_limit_mm': json.loads((ROOT/'designs/approved_parameter_bounds.json').read_text())['outer_radius_limit_mm'],
            'parameters': p}


def explicit_law(params):
    """The whole parametric law written as matrices (the form shown in the explainer)."""
    R, Phi, a = params['guide_radius_mm'], params['total_twist_deg'], params['twist_distribution']
    lam, kt = params['chord_scale'], params['thickness_ratio_multiplier']
    H, th_top = 410., 75.
    base, _ = extract_profiles()
    refs = sorted(align_profiles(base), key=lambda p: p['height_fraction'])
    # 1. deformation matrix per reference section, from its FIXED baseline chord direction d_i
    mats = []
    for p in refs:
        d = np.array(chord_frame(p)['axis']); n = np.array([-d[1], d[0]])
        A = lam*(np.outer(d, d)+kt*np.outer(n, n))
        M = np.eye(3); M[:2, :2] = A                        # homogeneous: (wx, wy, w) -> (A wx_y, w)
        mats.append(M)
    # 2. baseline compatible homogeneous poles H0[i][j]: arcs -> exact rational quadratic -> degree-elevated cubic
    rational = []
    for p in refs:
        q = dict(p); q['segments'] = [arc_as_nurbs(s) if s['type'] == 'arc' else s for s in p['segments']]
        rational.append(q)
    fam0 = [compatible_segments([r['segments'][j] for r in rational]) for j in range(3)]
    Hd = [[fam0[j][i].c@mats[i].T for j in range(3)] for i in range(3)]       # deformed reference poles
    knots = [fam0[j][0].t for j in range(3)]

    def theta(s):
        return th_top+Phi*(1-s-a*s*(1-s))

    def T(s):                                             # 4x3 placement matrix: world_h = T(s) @ (wq_r, wq_t, w)
        v = np.radians(theta(s))
        er = np.array([np.cos(v), 0, np.sin(v)]); et = np.array([-np.sin(v), 0, np.cos(v)])
        G = np.array([R*np.cos(v), H*s, R*np.sin(v)])
        return np.vstack([np.column_stack([er, et, G]), [0, 0, 1]])

    def poles(s):
        i = 0 if s <= .5 else 1; t = 2*s-i; b = 3*t*t-2*t**3
        P = [(1-b)*Hd[i][j]+b*Hd[i+1][j] for j in range(3)]
        return P

    def point(s, j, u, g1=True):
        P = poles(s)
        if g1:                                             # tangency repair, copied rule (see explainer step 5)
            join = P[2].copy()
            for arc, pole, end in [(0, 1, 0), (1, -2, -1)]:
                c = BSpline(knots[arc], P[arc], 3); h = c(1.); dh = c.derivative()(1.)
                tg = (dh[:2]*h[2]-h[:2]*dh[2])/h[2]**2; tg /= np.linalg.norm(tg)
                old = join[pole, :2]-join[end, :2]
                if old@tg < 0: tg = -tg
                join[pole, :2] = join[end, :2]+np.linalg.norm(old)*tg
            P[2] = join
        hloc = BSpline(knots[j], P[j], 3)(u)               # (w q_r, w q_t, w)
        X = T(s)@hloc
        return X[:3]/X[3]
    return point, theta, Hd, knots


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rep = {}
    base, _ = extract_profiles()
    # baseline reference sections
    sec = []
    for p in base:
        f = chord_frame(p)
        rat = dict(p); rat['segments'] = [arc_as_nurbs(s) if s['type'] == 'arc' else s for s in p['segments']]
        m = thickness_metrics(rat, f['axis'])
        sec.append({'name': p['name'], 's': p['height_fraction'],
                    'segments': [(s['type'], s.get('radius_mm'), s.get('signed_sweep_deg'), len(s.get('control_points_mm', [])) or None, s.get('degree')) for s in p['segments']],
                    'farthest_point_distance_mm': f['chord_mm'], 'chord_extent_mm': m['sampled_chord_mm'],
                    'max_thickness_mm': m['sampled_max_thickness_mm'], 't_over_c': m['sampled_t_over_c'],
                    'chord_direction': f['axis']})
    rep['baseline_sections'] = sec
    # explicit matrix law vs production SmoothSections, several designs (baseline, a corner, screen #39)
    cases = {'baseline': dict(guide_radius_mm=127.5, total_twist_deg=123., twist_distribution=0., chord_scale=1., thickness_ratio_multiplier=1., blade_count=3),
             'corner': dict(guide_radius_mm=112., total_twist_deg=148., twist_distribution=-.35, chord_scale=.85, thickness_ratio_multiplier=1.15, blade_count=4),
             'screen_39': dict(guide_radius_mm=129.02341687679291, total_twist_deg=105.0, twist_distribution=.29, chord_scale=1.09, thickness_ratio_multiplier=.86, blade_count=2)}
    merged = json.loads((ROOT/'distributed/manifest_screen_v2_64_merged.json').read_text())['rows']
    cases['screen_39'] = next(r['params'] for r in merged if r['index'] == 39)
    rep['matrix_vs_code'] = {}
    for name, p in cases.items():
        d = design(p)
        ctl = derived(d)
        law = SmoothSections(deform_profiles(extract_profiles()[0], ctl['chord_scale'], ctl['thickness_ratio_multiplier'], True), ctl['settings'])
        point, theta, Hd, knots = explicit_law(p)
        err, g1_shift = 0., 0.
        for s in np.linspace(0, 1, 41):
            for j in range(3):
                for u in np.linspace(0, 1, 21):
                    a = law.points(float(s), j, u)
                    err = max(err, float(np.linalg.norm(point(float(s), j, u)-a)))
                    g1_shift = max(g1_shift, float(np.linalg.norm(point(float(s), j, u, g1=False)-a)))
        # guide check at the sharp corner (segment 0, u=0 is the anchor)
        gerr = max(float(np.linalg.norm(law.points(float(s), 0, 0.)-frame(float(s), ctl['settings'])[0])) for s in np.linspace(0, 1, 41))
        rep['matrix_vs_code'][name] = {'params': p, 'max_point_difference_mm': err,
                                       'max_effect_of_tangency_repair_mm': g1_shift, 'anchor_on_guide_max_error_mm': gerr,
                                       'theta_deg_s0_s05_s1': [theta(0.), theta(.5), theta(1.)]}
    # smoothstep blend properties
    t = np.linspace(0, 1, 5)
    rep['smoothstep'] = {'b(t)': (3*t*t-2*t**3).tolist(), "b'(0)": 0., "b'(1)": 0.,
                         'note': 'zero slope at each reference section: shape is stationary in s at s=0, 0.5, 1'}
    # rotor replication matrix check
    v = np.array([10., 3., 4.]); al = np.radians(120.)
    Q = np.array([[np.cos(al), 0, -np.sin(al)], [0, 1, 0], [np.sin(al), 0, np.cos(al)]])
    w = Q@v
    rep['rotor_rotation'] = {'radius_preserved': bool(abs(np.hypot(w[0], w[2])-np.hypot(v[0], v[2])) < 1e-12),
                             'phase_change_deg': float(np.degrees(np.arctan2(w[2], w[0])-np.arctan2(v[2], v[0])) % 360)}
    (OUT/'check.json').write_text(json.dumps(rep, indent=1)+'\n')
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
