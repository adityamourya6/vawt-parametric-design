"""Morris (elementary effects) sensitivity of the two objectives to the five blade parameters, per blade count.

Evaluated on the Gaussian-process surrogates the optimiser itself uses (aero/bo_blades.gp), fitted to every valid
QBlade v3 result of the finished BO run (distributed/bo_v3). This is a surrogate-based screening, not new QBlade runs.
Design: r = 100 random Morris trajectories in the unit cube, p = 4 levels, step delta = p / (2 (p - 1)) = 2/3.
Outputs mu* (mean |elementary effect|, in the objective's units per full parameter range) and sigma.
Writes output/screening/morris/morris.json and morris.png. Usage: python tools/morris_surrogate.py
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aero import bo_blades as bo                                     # noqa: E402

OUT = ROOT/'output/screening/morris'
NAMES = ['Radius', 'Twist', 'Twist spread', 'Width', 'Thickness']   # unit-cube order of bo.space(n).encode
R, P, SEED = 100, 4, 0


def trajectories(k, r, p, rng):
    delta = p/(2*(p-1))
    grid = np.arange(p//2)/(p-1)                                     # start levels that allow a +delta step
    out = []
    for _ in range(r):
        x = rng.choice(grid, size=k)
        order = rng.permutation(k)
        sign = rng.choice([-1, 1], size=k)
        x = np.where(sign < 0, x+delta, x)                           # start high where the step is downward
        pts, idx = [x.copy()], []
        for i in order:
            x = x.copy(); x[i] += sign[i]*delta
            pts.append(x); idx.append((i, sign[i]))
        out.append((np.array(pts), idx))
    return out, delta


def morris(model, k, r, p, rng):
    traj, delta = trajectories(k, r, p, rng)
    ee = [[] for _ in range(k)]
    for pts, idx in traj:
        y = model.predict(pts)
        for j, (i, s) in enumerate(idx):
            ee[i].append((y[j+1]-y[j])/(s*delta))
    ee = [np.array(e) for e in ee]
    return {'mu_star': [float(np.abs(e).mean()) for e in ee], 'mu': [float(e.mean()) for e in ee],
            'sigma': [float(e.std(ddof=1)) for e in ee]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, _ = bo.all_rows()
    res = {'method': __doc__.strip().splitlines()[0], 'trajectories': R, 'levels': P, 'seed': SEED,
           'parameters': NAMES, 'by_blades': {}}
    for nb in bo.BLADES:
        b = bo.Blade(nb, rows)
        rng = np.random.default_rng(SEED+nb)
        res['by_blades'][str(nb)] = {
            'n_valid': len(b.valid),
            'power_cp': morris(bo.gp(b.Xv, b.cp), 5, R, P, rng),
            'torque_swing_dcq': morris(bo.gp(b.Xr, b.rip), 5, R, P, rng)}
    (OUT/'morris.json').write_text(json.dumps(res, indent=1)+'\n')
    for nb, d in res['by_blades'].items():
        print(nb, 'Cp mu*', np.round(d['power_cp']['mu_star'], 4), 'swing mu*', np.round(d['torque_swing_dcq']['mu_star'], 4))


if __name__ == '__main__':
    main()
