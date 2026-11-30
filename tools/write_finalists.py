"""Write the finalist list from the finished per-blade-count BO (plans/SCREEN_AND_CONFIRM.md A9, A18).

Rule: per blade count, the design with the best observed score for each weighting (power C, balanced 0.5C+0.5Rn,
ripple 0.2C+0.8Rn) over all valid designs (A18: no settle gate); if it is already a finalist of that blade count,
the next-best design of that search (A19, user decision), so there are 9 distinct designs.
Writes output/rotor_validation/finalists/finalists.json and copies each finalist's 17-station sections (the exact
export QBlade used) to output/rotor_validation/finalists/sections/. Usage: python tools/write_finalists.py
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aero import bo_blades as bo                                   # noqa: E402

OUT = ROOT/'output/rotor_validation/finalists'
CASES = ROOT/'output/screening/cases_v3'
# PC split (user, 2026-11-25: "4 in one pc 5 for one 0 for us")
PCS = {'pcA': ['N2_power', 'N2_ripple', 'N3_balanced', 'N4_ripple'],
       'pcB': ['N2_balanced', 'N3_power', 'N3_ripple', 'N4_power', 'N4_balanced']}


def picks(rows):
    """Per blade count, in the order power, balanced, ripple: the best design of each search; if that design is
    already a finalist of this blade count, the next-best design of that search (user 2026-11-25: take the
    runner-ups, so there are 9 distinct designs)."""
    out = {}
    for nb in bo.BLADES:
        b = bo.Blade(nb, rows)
        v = [r for r in b.valid if r.get('ripple_dcq') is not None]
        score = lambda r, w: w*(r['objective']-b.cr[0])/b.cr[1]+(1-w)*(b.rr[0]-r['ripple_dcq'])/b.rr[1]
        taken = set()
        for wname, w in bo.WEIGHTS.items():
            ranked = sorted(v, key=lambda r: -score(r, w))
            r = next(r for r in ranked if r['id'] not in taken)
            taken.add(r['id'])
            out[f'N{nb}_{wname}'] = {'row': r, 'searches': [wname], 'search_rank': ranked.index(r)+1,
                                     'score': score(r, w), 'search_best_score': score(ranked[0], w)}
    return out


def main():
    rows, _ = bo.all_rows()
    base = json.loads((ROOT/'output/screening/baseline_v3/result.json').read_text())
    (OUT/'sections').mkdir(parents=True, exist_ok=True)
    pc_of = {n: pc for pc, ns in PCS.items() for n in ns}
    fin = []
    for name, d in picks(rows).items():
        r = d['row']
        sec = OUT/'sections'/f'{name}.json'
        shutil.copyfile(CASES/r['id']/'sections.json', sec)
        fin.append({'name': name, 'id': r['id'], 'blade_count': int(r['params']['blade_count']), 'searches': d['searches'],
                    'search_rank': d['search_rank'], 'score': d['score'], 'search_best_score': d['search_best_score'],
                    'round': r['round'], 'params': r['params'], 'sections': str(sec.relative_to(ROOT)).replace('\\', '/'),
                    'pc': pc_of.get(name),
                    'screen': {'cp_mean': r['objective'], 'ripple_dcq': r['ripple_dcq'], 'power_w_mean': r.get('power_w_mean'),
                               'ripple_settled_24rev': bool(r.get('ripple_valid'))},
                    'vs_baseline_screen': {'d_cp': r['objective']-base['objective'],
                                           'd_power_w': (r.get('power_w_mean') or 0)-base['power_w_mean'],
                                           'ripple_ratio': r['ripple_dcq']/base['ripple_dcq']}})
    missing = [n for n in pc_of if n not in {f['name'] for f in fin}]
    assert not missing, f'PC split names not among finalists: {missing}'
    rep = {'rule': 'A9 per blade count and weighting, best observed score over all valid designs (A18: no settle gate); '
                   'A19: in the order power, balanced, ripple, a search whose best design is already a finalist of that '
                   'blade count takes its next-best design, so there are 9 distinct designs',
           'baseline_screen': {'cp_mean': base['objective'], 'ripple_dcq': base['ripple_dcq'], 'power_w_mean': base['power_w_mean']},
           'screen': 'QBlade screen v3 (with arms), 24 revolutions, mean over TSR 1.0/1.25/1.5, U 6 m/s; unvalidated; '
                     'ripple uncertain by up to about +-25% per design (A17c)',
           'pc_split': PCS, 'finalists': fin}
    (OUT/'finalists.json').write_text(json.dumps(rep, indent=1, default=str)+'\n')
    for f in fin:
        print(f['name'], f['id'], f['pc'], round(f['screen']['cp_mean'], 4), round(f['screen']['ripple_dcq'], 3))


if __name__ == '__main__':
    main()
