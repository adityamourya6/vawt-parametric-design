"""A18 calibration: does any 24-revolution settle statistic predict the long-run (revs 73-96) ripple? Run: PYTHONPATH=. python tools/settle_rule_calibration.py"""
import json, glob, numpy as np
from pathlib import Path
from scipy.stats import spearmanr
from aero import bo_settle as bs, bo_blades as bo, screen_evaluator as se
rows = [json.load(open(f)) for f in glob.glob('distributed/bo_v3/settle/*.json')]
def series(tr):  # mean over TSRs of window dcq, dict end->value, per TSR list too
    return {t: {e: d for e, d, _ in w} for t, w in tr.items()}
def new_ripple(s24):  # mean of windows ending 15..24 (revs 13-24) per TSR, then mean over TSRs
    return np.mean([np.mean([w[e] for e in (15, 18, 21, 24)]) for w in s24.values()])
def new_change(s24):  # per TSR: (mean revs 19-24) vs (mean revs 13-18)
    return max(abs((w[21]+w[24])/(w[15]+w[18])-1) for w in s24.values())
def ref(s):  # long-run value: mean of windows ending 75..96 (revs 73-96)
    return np.mean([np.mean([w[e] for e in range(75, 97, 3)]) for w in s.values()])
print('study designs: new 24-rev ripple vs long-run (revs 73-96)')
for nb in (2, 3, 4):
    v = [s for s in rows if int(s['blade_count']) == nb and s.get('trajectory')]
    if not v: continue
    ser = [series(s['trajectory']) for s in v]
    old = np.array([s['checks']['24']['ripple_dcq'] for s in v]); new = np.array([new_ripple(x) for x in ser]); lr = np.array([ref(x) for x in ser])
    ch = np.array([new_change(x) for x in ser])
    e_old, e_new = old/lr-1, new/lr-1
    print(nb, len(v), 'old err med %.3f p90|e| %.3f rho %.2f' % (np.median(e_old), np.percentile(abs(e_old), 90), spearmanr(old, lr).correlation if len(v) > 2 else np.nan),
          '| new err med %.3f p90|e| %.3f rho %.2f' % (np.median(e_new), np.percentile(abs(e_new), 90), spearmanr(new, lr).correlation if len(v) > 2 else np.nan),
          '| new change p50 %.3f p90 %.3f' % (np.median(ch), np.percentile(ch, 90)))
# dataset pass rates under candidate tolerances, using saved 24-rev histories
allrows, _ = bo.all_rows()
res = {}
miss = 0
for r in allrows:
    if not (r['feasible'] and r['valid']): continue
    w = Path('output/screening/cases_v3')/r['id']
    if not all((w/f'tsr{t:.2f}'/'history.csv').exists() for t in se.OBJECTIVE_TSRS):
        miss += 1; continue
    s24 = {str(t): {e: d for e, d, _ in bs.trajectory(w/f'tsr{t:.2f}')} for t in se.OBJECTIVE_TSRS}
    res.setdefault(int(r['params']['blade_count']), []).append((new_change(s24), bool(r.get('ripple_valid'))))
print('valid designs without saved history:', miss)
for nb, v in sorted(res.items()):
    ch = np.array([x[0] for x in v]); old = sum(x[1] for x in v)
    print(nb, 'n', len(v), 'old pass', old, ' '.join('tol%.2f:%d' % (t, (ch <= t).sum()) for t in (.05, .10, .15, .20)))
# does the 24-revolution change predict the error against the long-run value?
x, y, st = [], [], []
for s in rows:
    tr = s['trajectory']; lr = np.mean([np.mean([d for e, d, _ in w if e >= 75]) for w in tr.values()])
    x.append(s['checks']['24']['max_change']); y.append(abs(s['checks']['24']['ripple_dcq']/lr-1)); st.append(s['checks']['24']['settled'])
x, y, st = np.array(x), np.array(y), np.array(st)
print('n', len(x), 'spearman(|change at 24|, |error|) %.2f' % spearmanr(x, y).correlation)
print('settled at 24: n %d median |error| %.3f; unsettled: n %d median |error| %.3f' % (st.sum(), np.median(y[st]), (~st).sum(), np.median(y[~st])))
