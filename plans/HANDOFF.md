# Handoff: current state (2026-11-20)

This file supersedes the untracked `NEXT_STEPS_HANDOFF.md`, which is preserved untouched in the main checkout. Detailed history is in `plans/CURRENT_PROJECT_STATUS.md` and `CHANGELOG.md`.

## Goal
Parametric helical VAWT CAD (6 design inputs), ranked by a credible aerodynamic evaluator, then Bayesian optimisation, then CFD confirmation of the top designs.

## Branches
- `experiment/rotor-evaluator-validation`: rotor-level evaluator qualification. This file lives here.
- `experiment/e387-*`: E387 section CFD convergence work, a side check and not on the critical path.
- Nothing from either branch is merged to `main` yet.

## Approved inputs
- Rotation: rounded leading edge first (`aero/operating_policy.json`).
- Operating conditions: 6 m/s design, 4–10 m/s evaluation, current CAD size (`aero/operating_conditions.json`). Blade chord Reynolds number is about 3e4 to 2e5.

## Evaluator status
| Route | Result | Evidence |
| --- | --- | --- |
| Straight DMS | Fails measured UNH-RVAT data (3–4× low, mostly no solution) | `output/rotor_validation/20261120/REPORT.md` |
| QBlade LLFVW + OYE, straight c/R 0.28 | **Passes** at 1.0 and 0.6 m/s (tag `qblade-straight-rotor-validation-v1`) | `output/rotor_validation/20261120/qblade_llfvw*/REPORT.md` |
| QBlade on helical design (c/R ≈ 0.8, NACA 0021 stand-in polar) | Fails feasibility: resolution sensitivity, drift at TSR 3 | `output/helical_qblade/20261120/REPORT.md` |
| QBlade helical geometry placement | **Passes** (≤ 0.33 mm, ≤ 0.42°); failure is not an input error | `output/helical_qblade/20261120/geometry_check/REPORT.md` |
| SU2 2D URANS vs QBlade at c/R 0.8 (control at 0.28) | **Running** (preregistered `d5323b8`) | `output/su2_rotor2d/20261120/` |

## Next decisions
1. **SU2 comparison:** run `python -m aero.su2_rotor_campaign evaluate`, then report against the preregistered gates.
2. **If QBlade is usable at c/R ≈ 0.8:** rank designs with QBlade (24 revolutions, check panel count) using polars for the recovered profiles.
3. **If QBlade is not usable:** either use SU2 2D as the evaluator with a small Bayesian-optimisation budget, or widen the design space toward c/R 0.3–0.5. That is a user decision.
4. **Needed in either case:** polars for the recovered profiles over Re 3e4 to 2e5, from XFOIL plus a documented 360° extrapolation. Check that the polar choice does not change the design ranking.

## Working rules
See `AGENTS.md`. Preregister acceptance criteria before runs, commit and push each step, never retune gates after results, and report the actual validation scope.
