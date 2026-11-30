"""QBlade station-count diagnostic (scope: output/rotor_validation/20261121/fluent3d/station_check/SCOPE.md)."""
import json
from pathlib import Path

from aero import screen_evaluator as se
from aero.geometry import export_geometry

SRC = Path('output/aero_foundation/20261109/accepted_sections')
OUT = Path('output/rotor_validation/20261121/fluent3d/station_check')
TSRS = (1.25, 1.75)


def main():
    res = {}
    for d in ('doe1105base', 'doe1105c02', 'doe1105c08'):
        acc = json.loads((SRC/f'{d}.json').read_text())
        params = dict(acc['design']['parameters'])
        params['blade_count'] = acc['blade_count']
        design = dict(acc['design'])
        res[d] = {}
        for n in (17, 33):
            g = export_geometry(design, station_count=n)
            r = se.evaluate(g, params, workdir=OUT/'cases'/f'{d}_st{n}', tsrs=TSRS)
            res[d][n] = {t: r['details']['points'][str(t)] for t in TSRS}
            print(d, n, {t: round(p['cp'], 4) for t, p in res[d][n].items()}, flush=True)
        res[d]['delta_33_minus_17'] = {t: res[d][33][t]['cp']-res[d][17][t]['cp'] for t in TSRS}
    flat = [abs(v) for d in res.values() for v in d['delta_33_minus_17'].values()]
    res['max_abs_delta'] = max(flat)
    res['station_count_negligible'] = max(flat) <= .01
    (OUT/'results.json').write_text(json.dumps(res, indent=1, default=str)+'\n')
    print(json.dumps({'max_abs_delta': res['max_abs_delta'], 'negligible': res['station_count_negligible']}))


if __name__ == '__main__':
    main()
