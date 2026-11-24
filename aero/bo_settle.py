"""Re-settle promising 'ripple not settled' designs before the final picks (plans/SCREEN_AND_CONFIRM.md A17).

After the per-blade-count BO has stopped, for each blade count the hollow designs (valid power, ripple not settled)
that rank highest by the ripple-focused score (0.2 C + 0.8 Rn) and by the balanced score (0.5 C + 0.5 Rn) -- top K
each, merged -- are run again in QBlade v3 with 48 revolutions, and with 96 if the ripple has still not settled
(cap; user: run until the ripple settles). Their ripple and ripple-valid flag then come from the longest run made
(same 5% rule between the last two 3-revolution windows). Cp stays the 24-revolution screen value, so every
design's power is compared on the same footing; the longer runs' Cp is recorded next to it.
Results: distributed/bo_v3/settle/<id>.json.

Ranking check (A17b): 2 further designs per blade count, drawn at random (fixed seed) from all valid designs not
already selected, settled or not, are run once at 48 revolutions. `report` compares the 24- and 48-revolution
ripple of every re-run design: Spearman rho per blade count, and the relative change.

  python -m aero.bo_settle select           # list the designs that would be re-run, from the data so far
  python -m aero.bo_settle run [--wait]      # re-run them on both GPUs; --wait starts once the BO has stopped
  python -m aero.bo_settle report            # ranking check: 24- vs 48-revolution ripple
"""
import argparse
import random
import json
import queue
import threading
import time
from pathlib import Path

from aero import bo_blades as bo
from aero import optimisation as op
from aero import screen_evaluator as se

K = 3
N_RANDOM = 2                    # A17b ranking check, per blade count
SEED = 17
RHO_OK = .7                     # A17b: ranking holds if Spearman rho >= this in every blade count
REVS = (48, 96)                 # each attempt starts from scratch; stop at the first that settles
DEVICES = (1, 2)
OUT = bo.RUN/'settle'
CASES = Path('output/screening/cases_v3_r48')


def select(rows, k=K):
    """{blade count: [rows]} of hollow designs to re-run: top k by ripple score and top k by balanced score, merged."""
    picks = {}
    for nb in bo.BLADES:
        b = bo.Blade(nb, rows)
        hollow = [r for r in b.valid if not r.get('ripple_valid') and r.get('ripple_dcq') is not None]
        score = lambda r, w: w*(r['objective']-b.cr[0])/b.cr[1]+(1-w)*(b.rr[0]-r['ripple_dcq'])/b.rr[1]
        chosen = {}
        for w in (bo.WEIGHTS['ripple'], bo.WEIGHTS['balanced']):
            for r in sorted(hollow, key=lambda r: -score(r, w))[:k]:
                chosen[r['id']] = r
        picks[nb] = list(chosen.values())
    return picks


def random_check(rows, picks, n=N_RANDOM, seed=SEED):
    """{blade count: [rows]}: n valid designs per blade count drawn at random, excluding those in picks."""
    rng = random.Random(seed)
    out = {}
    for nb in bo.BLADES:
        taken = {r['id'] for r in picks.get(nb, [])}
        pool = sorted((r for r in bo.Blade(nb, rows).valid if r['id'] not in taken and r.get('ripple_dcq') is not None),
                      key=lambda r: r['id'])
        out[nb] = rng.sample(pool, min(n, len(pool)))
    return out


def run_one(r, device, revs=REVS, purpose='resettle'):
    f = OUT/f"{r['id']}.json"
    if f.exists():
        return json.loads(f.read_text())
    space = bo.space(int(r['params']['blade_count']))
    geometry, why = op.geometry_gate(space, r['params'], r['id'])
    if geometry is None:
        res = {'id': r['id'], 'error': why}
    else:
        res = {'id': r['id'], 'blade_count': r['params']['blade_count'], 'ripple_dcq_24': r['ripple_dcq'],
               'cp_24': r['objective'], 'ripple_valid_24': bool(r.get('ripple_valid')), 'purpose': purpose,
               'attempts': []}
        for n in revs:
            t0 = time.time()
            ev = se.evaluate_v3(geometry, r['params'], workdir=CASES/f"{r['id']}_r{n}", revolutions=n, device=device)
            att = {'revolutions': n, 'ripple_dcq': ev.get('ripple_dcq'), 'ripple_valid': bool(ev.get('ripple_valid')),
                   'cp': ev.get('objective'), 'valid': bool(ev.get('valid')), 'wall_min': (time.time()-t0)/60,
                   'ripple_change': {t: p.get('ripple_change_rel') for t, p in ((ev.get('details') or {}).get('points') or {}).items()}}
            res['attempts'].append(att)
            print(json.dumps({'id': r['id'], **{k: att[k] for k in ('revolutions', 'ripple_dcq', 'ripple_valid', 'wall_min')}}), flush=True)
            if att['ripple_valid'] or not att['valid']:
                break
        last = res['attempts'][-1]
        res.update(revolutions=last['revolutions'], ripple_dcq_48=last['ripple_dcq'], ripple_valid_48=last['ripple_valid'],
                   cp_48=last['cp'], valid_48=last['valid'])
    OUT.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(res, indent=1, default=str)+'\n')
    return res


def run(wait=False):
    while wait and not (bo.RUN/'done.json').exists():
        time.sleep(300)
    rows, _ = bo.all_rows()
    picks = select(rows)
    check = random_check(rows, picks)
    (bo.RUN/'settle_selection.json').write_text(json.dumps(
        {'resettle': {str(nb): [r['id'] for r in v] for nb, v in picks.items()},
         'random_check': {str(nb): [r['id'] for r in v] for nb, v in check.items()}, 'seed': SEED}, indent=1)+'\n')
    q = queue.Queue()
    for nb in sorted(picks, reverse=True):          # slowest (4-blade) first, so both GPUs finish together
        for r in picks[nb]:
            q.put((r, REVS, 'resettle'))
        for r in check[nb]:
            q.put((r, REVS[:1], 'random_check'))

    def worker(dev):
        while True:
            try:
                r, revs, purpose = q.get_nowait()
            except queue.Empty:
                return
            try:
                run_one(r, dev, revs, purpose)
            except Exception as e:
                print(json.dumps({'id': r['id'], 'error': f'{type(e).__name__}: {e}'[:300]}), flush=True)
    th = [threading.Thread(target=worker, args=(d,)) for d in DEVICES]
    [t.start() for t in th]
    [t.join() for t in th]
    (bo.RUN/'settle_done.json').write_text(json.dumps({'designs': sum(len(v) for v in picks.values()),
                                                       'random_check': sum(len(v) for v in check.values())})+'\n')
    print(json.dumps(report()), flush=True)


def spearman(a, b):
    from scipy.stats import spearmanr
    return float(spearmanr(a, b).correlation) if len(a) >= 3 else None


def report():
    """A17b ranking check over every design re-run at 48 revolutions: does the 24-revolution ripple order hold?"""
    per = {}
    for f in sorted(OUT.glob('*.json')):
        s = json.loads(f.read_text())
        a = next((a for a in s.get('attempts', []) if a['revolutions'] == 48 and a['valid'] and a['ripple_dcq'] is not None), None)
        if a and s.get('ripple_dcq_24') is not None:
            per.setdefault(int(s['blade_count']), []).append((s['ripple_dcq_24'], a['ripple_dcq'], a['ripple_valid']))
    out = {}
    for nb, v in sorted(per.items()):
        r24, r48 = [x[0] for x in v], [x[1] for x in v]
        rel = sorted(abs(b-a)/abs(a) for a, b in zip(r24, r48) if a)
        out[nb] = {'n': len(v), 'rho': spearman(r24, r48), 'median_rel_change': rel[len(rel)//2] if rel else None,
                   'settled_at_48': sum(x[2] for x in v)}
    rhos = [o['rho'] for o in out.values()]
    verdict = ('too few points' if not rhos or any(r is None for r in rhos) else
               'holds' if all(r >= RHO_OK for r in rhos) else 'does not hold')
    res = {'per_blades': out, 'rho_threshold': RHO_OK, 'verdict': verdict}
    (bo.RUN/'settle_check.json').write_text(json.dumps(res, indent=1)+'\n')
    return res


def apply(rows):
    """Rows with ripple fields replaced by the 48-revolution re-run where one exists (Cp unchanged)."""
    out = []
    for r in rows:
        f = OUT/f"{r['id']}.json"
        if f.exists():
            s = json.loads(f.read_text())
            if s.get('ripple_dcq_48') is not None and s.get('valid_48'):
                r = dict(r, ripple_dcq=s['ripple_dcq_48'], ripple_valid=s['ripple_valid_48'], resettled=True)
        out.append(r)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=('select', 'run', 'report'))
    ap.add_argument('--wait', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'select':
        rows, _ = bo.all_rows()
        for nb, v in select(rows).items():
            print(nb, [(r['id'], round(r['objective'], 4), round(r['ripple_dcq'], 3)) for r in v])
        print('random check', {nb: [r['id'] for r in v] for nb, v in random_check(rows, select(rows)).items()})
    elif a.cmd == 'report':
        print(json.dumps(report(), indent=1))
    else:
        run(a.wait)


if __name__ == '__main__':
    main()
