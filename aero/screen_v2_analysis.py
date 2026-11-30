"""Summary of the 64-design QBlade screen v2 (plans/SCREEN_AND_CONFIRM.md, amendments A2, A4, A5).

QBlade screen numbers are UNVALIDATED and used for ranking only. Ripple is 'QBlade ripple, unvalidated'
(its ranking disagreed with Fluent at TSR 1.25: qblade_vs_fluent/REPORT.md).
Usage: python -m aero.screen_v2_analysis
"""
import json
from pathlib import Path

import numpy as np

MERGED = Path('distributed/manifest_screen_v2_64_merged.json')
OUT = Path('output/screening/v2_64')
RESOLVE = .04            # A5: power differences below this are 'not resolved by the screen' (estimate)
KEYS = ('guide_radius_mm', 'total_twist_deg', 'twist_distribution', 'chord_scale', 'thickness_ratio_multiplier',
        'blade_count')


def pareto(rows):
    """Non-dominated set: maximise objective (mean Cp), minimise ripple_dcq."""
    front = []
    for a in rows:
        if not any(b['objective'] >= a['objective'] and b['ripple_dcq'] <= a['ripple_dcq'] and
                   (b['objective'] > a['objective'] or b['ripple_dcq'] < a['ripple_dcq']) for b in rows):
            front.append(a)
    return sorted(front, key=lambda r: -r['objective'])


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def main():
    rows = json.loads(MERGED.read_text())['rows']
    valid = [r for r in rows if r['valid']]
    best = max(r['objective'] for r in valid)
    by_power = sorted(valid, key=lambda r: -r['objective'])
    rip_ok = [r for r in valid if r['ripple_valid']]
    by_ripple = sorted(rip_ok, key=lambda r: r['ripple_dcq'])
    front = pareto(valid)
    gamma = [p['gamma_ceiling_steps'] for r in valid for p in r['details']['points'].values()
             if p.get('gamma_ceiling_steps') is not None]

    def brief(r):
        return {'id': r['id'], 'index': r['index'], 'mean_cp': r['objective'], 'ripple_dcq': r['ripple_dcq'],
                'ripple_valid': r['ripple_valid'], 'gap_to_best': best-r['objective'],
                'resolved_from_best': best-r['objective'] >= RESOLVE,
                'cp_by_tsr': {t: p['cp'] for t, p in r['details']['points'].items()},
                'params': {k: r['params'][k] for k in KEYS}}

    blades = {}
    for b in (2, 3, 4):
        s = [r for r in valid if int(r['params']['blade_count']) == b]
        blades[b] = {'n_valid': len(s), 'mean_cp_median': float(np.median([r['objective'] for r in s])) if s else None,
                     'mean_cp_max': max((r['objective'] for r in s), default=None),
                     'ripple_median': float(np.median([r['ripple_dcq'] for r in s])) if s else None}
    corr = {k: spearman([r['params'][k] for r in valid], [r['objective'] for r in valid]) for k in KEYS}
    corr_rip = {k: spearman([r['params'][k] for r in valid], [r['ripple_dcq'] for r in valid]) for k in KEYS}
    summary = {
        'label': 'QBlade screen v2, unvalidated (RMS 0.06-0.3 on measured rotors); rank only; ripple unvalidated',
        'n_total': len(rows), 'n_valid': len(valid), 'n_ripple_valid': len(rip_ok),
        'invalid': [{'id': r['id'], 'index': r['index'], 'reason': r.get('gate_reason'),
                     'feasible': r['feasible'],
                     'periodic': {t: p.get('periodic') for t, p in ((r.get('details') or {}).get('points') or {}).items()}}
                    for r in rows if not r['valid']],
        'best_mean_cp': best,
        'within_resolution_of_best': [r['id'] for r in by_power if best-r['objective'] < RESOLVE],
        'top_power': [brief(r) for r in by_power[:10]],
        'top_ripple_valid_only': [brief(r) for r in by_ripple[:10]],
        'pareto_front_all_valid': [brief(r) for r in front],
        'by_blade_count': blades,
        'spearman_param_vs_mean_cp': corr, 'spearman_param_vs_ripple': corr_rip,
        'spearman_mean_cp_vs_ripple': spearman([r['objective'] for r in valid], [r['ripple_dcq'] for r in valid]),
        'gamma_ceiling_steps': {'points': len(gamma), 'points_with_any': int(sum(g > 0 for g in gamma)),
                                'max': max(gamma) if gamma else None},
        'all_valid': [brief(r) for r in by_power]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'summary.json').write_text(json.dumps(summary, indent=1)+'\n')
    print(json.dumps({k: summary[k] for k in ('n_total', 'n_valid', 'n_ripple_valid', 'best_mean_cp',
                                              'within_resolution_of_best', 'by_blade_count',
                                              'spearman_param_vs_mean_cp', 'spearman_param_vs_ripple',
                                              'spearman_mean_cp_vs_ripple', 'gamma_ceiling_steps', 'invalid')},
                     indent=1))
    for name in ('top_power', 'top_ripple_valid_only', 'pareto_front_all_valid'):
        print(name)
        for r in summary[name]:
            p = r['params']
            print(f"  #{r['index']:2d} {r['id']} cp={r['mean_cp']:+.3f} rip={r['ripple_dcq']:.3f} rv={int(r['ripple_valid'])} "
                  f"gap={r['gap_to_best']:.3f} B={p['blade_count']} R={p['guide_radius_mm']:.0f} tw={p['total_twist_deg']:.0f} "
                  f"td={p['twist_distribution']:+.2f} c={p['chord_scale']:.2f} t={p['thickness_ratio_multiplier']:.2f} "
                  f"cps={[round(v, 3) for v in r['cp_by_tsr'].values()]}")


if __name__ == '__main__':
    main()
