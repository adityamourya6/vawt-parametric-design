"""Finalist selection, plans/SCREEN_AND_CONFIRM.md section 3 (fixed rule), applied to the 64-design screen v2.

Section 3: 6 by score, skipping any design within 0.1 (unit-cube distance) of an already chosen one; then 4 by
diversity: top 25% of valid designs excluding those 6, k-means (k = 4, seed 0) on unit-cube coordinates, the
highest-scoring design in each cluster.

Details the plan leaves open, fixed here BEFORE running (2026-11-23):
- score = the screen objective (mean Cp over TSR 1.0/1.25/1.5, amendment A2); ripple is not used (A2: it is
  only optimised if QBlade can rank it, and it could not: qblade_vs_fluent/REPORT.md).
- unit-cube coordinates = the manifest's Sobol 'u' vector (all 6 dimensions, blade count included);
  distance = Euclidean.
- top 25% of valid designs = ceil(0.25 * n_valid) by score, then the 6 by-score finalists are removed.
- k-means: scikit-learn KMeans(n_clusters=4, random_state=0, n_init=10).
Usage: python -m aero.select_finalists
"""
import json
import math
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans

MERGED = Path('distributed/manifest_screen_v2_64_merged.json')
OUT = Path('output/screening/v2_64/finalists.json')


def main(rows=None, out=OUT, coords=lambda r: np.array(r['u'])):
    rows = [r for r in (rows if rows is not None else json.loads(MERGED.read_text())['rows']) if r['valid']]
    rows.sort(key=lambda r: -r['objective'])
    u = {r['id']: coords(r) for r in rows}
    by_score, skipped = [], []
    for r in rows:
        if len(by_score) == 6:
            break
        near = [c['id'] for c in by_score if np.linalg.norm(u[r['id']]-u[c['id']]) < .1]
        (skipped.append({'id': r['id'], 'too_close_to': near}) if near else by_score.append(r))
    n_top = math.ceil(.25*len(rows))
    chosen = {r['id'] for r in by_score}
    pool = [r for r in rows[:n_top] if r['id'] not in chosen]
    km = KMeans(n_clusters=4, random_state=0, n_init=10).fit(np.array([u[r['id']] for r in pool]))
    clusters = {}
    for r, lab in zip(pool, km.labels_):
        clusters.setdefault(int(lab), []).append(r)
    by_div = [max(m, key=lambda r: r['objective']) for _, m in sorted(clusters.items())]

    def brief(r, how):
        return {'id': r['id'], 'index': r['index'], 'how': how, 'mean_cp': r['objective'],
                'ripple_dcq': r['ripple_dcq'], 'ripple_valid': r['ripple_valid'], 'params': r['params'], 'u': r['u']}
    fin = [brief(r, 'score') for r in by_score]+[brief(r, f'diversity cluster {c}') for c, r in
                                                  zip(sorted(clusters), by_div)]
    ids = [f['id'] for f in fin]
    d = [float(np.linalg.norm(u[a]-u[b])) for i, a in enumerate(ids) for b in ids[i+1:]]
    rep = {'label': 'QBlade screen v2 ranks only, unvalidated; finalists go to Fluent only after plan section 4',
           'rule': 'plans/SCREEN_AND_CONFIRM.md section 3; open details fixed in aero/select_finalists.py docstring',
           'n_valid': len(rows), 'top25_size': n_top, 'skipped_for_spacing': skipped,
           'clusters': {str(c): [r['id'] for r in m] for c, m in sorted(clusters.items())},
           'min_pairwise_unit_distance': min(d), 'finalists': fin}
    Path(out).write_text(json.dumps(rep, indent=1)+'\n')
    print(json.dumps({k: rep[k] for k in ('n_valid', 'top25_size', 'skipped_for_spacing', 'clusters',
                                          'min_pairwise_unit_distance')}, indent=1))
    for f in fin:
        p = f['params']
        print(f"#{f['index']:4d} {f['id']} {f['how']:22s} cp={f['mean_cp']:+.3f} rip={f['ripple_dcq']:.3f} "
              f"rv={int(f['ripple_valid'])} B={p['blade_count']} R={p['guide_radius_mm']:.0f} "
              f"tw={p['total_twist_deg']:.0f} td={p['twist_distribution']:+.2f} c={p['chord_scale']:.2f} "
              f"t={p['thickness_ratio_multiplier']:.2f}")


def combined():
    """Preregistration A6.4: same rule on 64 Sobol + 20 BO designs. Coordinates: blade-count coordinate snapped to
    its bin centre for every design (BO designs are stored snapped, Sobol ones raw); the raw-u pick is also written."""
    from aero import bo_screen as bo
    rows = bo.dataset()
    main(rows, 'output/screening/bo_v2/finalists.json', coords=lambda r: bo.snap(r['u']))
    main(rows, 'output/screening/bo_v2/finalists_stored_u.json')


if __name__ == '__main__':
    import sys
    combined() if 'combined' in sys.argv else main()
