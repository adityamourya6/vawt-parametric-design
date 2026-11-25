"""Export the per-blade-count BO run (aero/bo_blades.py, distributed/bo_v3) as three CSV tables for the dashboard.

designs.csv  : every evaluated design (start set and BO proposals) with its screen Cp, ripple, power and parameters
progress.csv : best-so-far weighted score (0-1, the search's own normalised score) per search and round
blades.csv   : best Cp and lowest ripple (ripple-valid) so far, per blade count and round
searches.csv : status of the nine searches (active / stopped / not run), rounds used, reason
Writes output/screening/bo_v3_dashboard/. Usage: python tools/bo_dashboard_export.py
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aero import bo_blades as bo                  # noqa: E402

OUT = ROOT/'output/screening/bo_v3_dashboard'
KEYS = ('guide_radius_mm', 'total_twist_deg', 'twist_distribution', 'chord_scale', 'thickness_ratio_multiplier')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, _ = bo.all_rows()
    meta = {}
    for f in bo.manifests():
        for d in json.loads(f.read_text())['designs']:
            meta[d['id']] = d
    with (OUT/'designs.csv').open('w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['id', 'blades', 'origin', 'round', 'search', 'valid', 'ripple_valid', 'cp', 'ripple', 'power_w',
                    'radius_mm', 'twist_deg', 'twist_distribution', 'chord_scale', 'thickness'])
        for r in rows:
            d, p = meta.get(r['id'], {}), r['params']
            ok = bool(r['feasible'] and r['valid'])
            w.writerow([r['id'], p['blade_count'], 'start' if r['round'] == 0 else 'BO', r['round'], d.get('search', ''),
                        int(ok), int(bool(r.get('ripple_valid')) and ok),
                        f"{r['objective']:.5f}" if ok else '', f"{r['ripple_dcq']:.4f}" if ok and r.get('ripple_dcq') is not None else '',
                        f"{r['power_w_mean']:.4f}" if ok and r.get('power_w_mean') is not None else '',
                        *(f'{p[k]:.4f}' for k in KEYS)])
    n_rounds = len(bo.manifests())
    state = json.loads((bo.RUN/'state.json').read_text())
    with (OUT/'blades.csv').open('w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['blades', 'round', 'best_cp', 'lowest_ripple', 'designs'])
        for nb in bo.BLADES:
            for rnd in range(n_rounds):
                v = [r for r in rows if r['params']['blade_count'] == nb and r['round'] <= rnd and r['feasible'] and r['valid']]
                rv = [r['ripple_dcq'] for r in v if r.get('ripple_valid') or not bo.SETTLE_GATE]     # A18
                w.writerow([nb, rnd, f"{max(r['objective'] for r in v):.5f}" if v else '', f'{min(rv):.4f}' if rv else '',
                            sum(1 for r in rows if r['params']['blade_count'] == nb and r['round'] <= rnd)])
    with (OUT/'progress.csv').open('w', newline='') as fh, (OUT/'searches.csv').open('w', newline='') as sh:
        w, ws = csv.writer(fh), csv.writer(sh)
        w.writerow(['search', 'blades', 'weighting', 'round', 'best_score'])
        ws.writerow(['search', 'blades', 'weighting', 'status', 'rounds', 'best_score', 'reason'])
        for nb in bo.BLADES:
            b = bo.Blade(nb, rows)
            for wname, wt in bo.WEIGHTS.items():
                key = f'N{nb}_{wname}'
                best = None
                for rnd in range(n_rounds):
                    v = b.score_obs(wt, upto=rnd)
                    if v != float('-inf'):
                        best = v
                        w.writerow([key, nb, wname, rnd, f'{v:.4f}'])
                s = state['searches'].get(key, {})
                ws.writerow([key, nb, wname, s.get('status', 'active'), s.get('rounds', 0),
                             f'{best:.4f}' if best is not None else '', s.get('stop_reason', s.get('note', ''))])
    print(OUT, len(rows), 'designs', n_rounds, 'rounds written')


if __name__ == '__main__':
    main()
