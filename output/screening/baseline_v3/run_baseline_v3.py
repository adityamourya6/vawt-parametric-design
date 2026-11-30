"""Baseline (doe1105base parameters) through the same QBlade screen v3 as the BO designs, for relative comparisons."""
import json
from pathlib import Path
from aero import bo_blades as bo, optimisation as op, screen_evaluator as se
P = json.loads(Path('designs/helical_native_baseline.json').read_text())['parameters']
OUT = Path('output/screening/baseline_v3')
geometry, why = op.geometry_gate(bo.space(3), P, 'baseline_v3')
assert geometry is not None, why
ev = se.evaluate_v3(geometry, P, workdir=OUT/'case', device=2)
(OUT/'result.json').write_text(json.dumps({'params': P, **ev}, indent=1, default=str)+'\n')
print(json.dumps({k: ev.get(k) for k in ('objective', 'ripple_dcq', 'ripple_valid', 'valid', 'power_w_mean')}))
