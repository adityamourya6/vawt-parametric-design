"""QBlade screening evaluator v2 (amendment A2: TSR 1.0-1.5, power + ripple) on baseline, C02 and C08.
Comparison data for the Fluent design runs (fluent3d/PREREGISTRATION_C.md). Uncalibrated, unvalidated.
Usage: python -m aero.qblade_v2_three
"""
import json
from pathlib import Path

from aero import screen_evaluator as se

SRC = Path('output/aero_foundation/20261109/accepted_sections')
OUT = Path('output/rotor_validation/20261121/fluent3d/qblade_v2')


def main():
    res = {}
    for d in ('doe1105base', 'doe1105c02', 'doe1105c08'):
        acc = json.loads((SRC/f'{d}.json').read_text())
        params = {'blade_count': acc['blade_count']}
        r = se.evaluate(acc, params, workdir=OUT/'cases'/d)
        res[d] = {'objective_mean_cp': r['objective'], 'ripple_dcq': r['ripple_dcq'], 'valid': r['valid'],
                  'points': r['details']['points']}
        print(d, json.dumps({k: res[d][k] for k in ('objective_mean_cp', 'ripple_dcq', 'valid')}), flush=True)
    res['label'] = 'QBlade screen v2, uncalibrated and unvalidated (power and ripple)'
    (OUT/'results.json').write_text(json.dumps(res, indent=1, default=str)+'\n')


if __name__ == '__main__':
    main()
