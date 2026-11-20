# Bayesian optimisation framework (ready; no qualified evaluator attached yet)

Code: `aero/optimisation.py`. Tests: `tests/test_optimisation.py`.

## What it does
1. **Search space:** the approved bounds (`designs/approved_parameter_bounds.json`): guide radius 110–130 mm, total twist 90–150°, twist distribution −0.4 to 0.4, chord scale 0.8–1.2, thickness multiplier 0.8–1.2, and blade count 2/3/4 encoded as a rounded sixth dimension.
2. **Geometry gate:** each candidate is turned into a design and exported with `aero/geometry.export_geometry` in pure Python (about 2 s, no SolidWorks). It is rejected if export fails or if the **sampled** outer radius exceeds the approved 137.967 mm envelope.
3. **Evaluator:** pluggable, `evaluator(geometry, params) -> {'objective', 'valid', 'details'}`. Evaluator exceptions are logged and treated as invalid, never fatal.
4. **Search loop:**
   - Sobol initial sample (2·dim + 2 = 14 points);
   - GP surrogate (Matern 5/2 with ARD, plus a noise term);
   - GP-classifier probability of feasibility;
   - acquisition = expected improvement × P(feasible), maximised by Sobol screening followed by L-BFGS-B.
5. **Log:** every evaluation is appended to a JSON-lines log, so a run resumes from its log without changing earlier rows.

## Demonstration (`standin_demo/log.jsonl`)
- A **non-physical** stand-in objective was used, with the real geometry gate.
- 24 evaluations: 21 passed the envelope screen.
- The 3 rejections all combined chord scale near 1.2 with guide radius above 124 mm (139–144 mm against a 138 mm limit).
- The demonstration proves the loop works; it is **not** a design result.

## Before use for design choice
- **Evaluator:** attach one only after it passes the ordering test (`output/ordering_test/20261121/PREREGISTRATION.md`); twist effects also need the 3D check.
- **Final candidates** must still pass the native CAD build, the exact envelope bound, supports and contact checks. The sampled-radius screen is not a substitute. Earlier native loft failures (C03–C06) are not predicted by the Python export.
