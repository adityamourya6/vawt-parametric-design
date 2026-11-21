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
| QBlade LLFVW + OYE, straight c/R 0.28 | **Promising, one rotor only.** 0.6 m/s passes every preregistered gate. 1.0 m/s **failed** its preregistered periodicity gate (−0.0115 > 0.010) and passed only in a labelled post-hoc 24-revolution rerun. Both speeds are the same rotor: this is evidence across operating conditions, not across geometries. (The pushed tag `qblade-straight-rotor-validation-v1` overstates this as "passes at 1.0 and 0.6"; this row is the corrected statement.) | `output/rotor_validation/20261120/qblade_llfvw*/REPORT.md` |
| QBlade on helical design (c/R ≈ 0.8, NACA 0021 stand-in polar) | Fails feasibility: resolution sensitivity, drift at TSR 3 | `output/helical_qblade/20261120/REPORT.md` |
| QBlade helical geometry placement | **Passes** (≤ 0.33 mm, ≤ 0.42°); failure is not an input error | `output/helical_qblade/20261120/geometry_check/REPORT.md` |
| SU2 2D URANS vs QBlade at c/R 0.8 (control at 0.28) | **Inconclusive (numerics)**, 2026-11-21: N1, N4 inner mean (−0.033) and AN1 fail. Ordering-test R3 therefore fails too. See `output/su2_rotor2d/20261120/REPORT.md`. Preregistered `d5323b8`. Amendment A adds the actual wrapped CAD section; amendment B adds an inner-iteration gate and fixes the decision logic so failed numerics give "inconclusive", never a pass. | `output/su2_rotor2d/20261120/` |
| Corrected 3D helical QBlade (unwrapped placement, hybrid polars) | Numerically stable, but F4 fails (circulation cap). Cp is negative at every TSR. | `output/helical_qblade/20261121/REPORT.md` |
| Wind sweep 4–10 m/s and low TSR (information) | Hybrid: negative everywhere. XFOIL-only (optimistic): at most Cp ≈ +0.05. No hidden peak at TSR 0.5–0.75. | `…/20261121/wind_sweep/REPORT.md` |
| Lower-solidity what-if (information) | Same sections at σ 0.35–0.75: still at most +0.05. **Low-Re section drag and stall, not solidity, is the main limit in this model.** | `…/20261121/solidity_whatif/REPORT.md` |
| Ordering test, fast routes (SU2 reference pending) | Rankings flip with the polar choice (XFOIL-only: c03 best; both hybrids: c08 best). c08 fails O0 on every route, as preregistered. | `output/ordering_test/20261121/` |
| Recovered section shape | Conformally wrapped on the rotation circle (camber line 0.125–0.128 m from the axis): the 9% camber and 12.8° chord angle are one feature. A symmetric stand-in polar with 12.8° twist misrepresents it. XFOIL coverage on the real section is poor at these Reynolds numbers. | `aero/profile_polars.py`, `PREREGISTRATION_A.md` |

## Assumption register (2026-11-21)
`plans/ASSUMPTION_REGISTER.md` grades every assumption and sets the plan. The hybrid-polar "realistic" route is contradicted by measured small high-solidity rotors, so **all what-if conclusions are provisional** until the evaluator is qualified in our regime (Phase 1).

## Next decisions
0. **Polar route is the deciding uncertainty.** The XFOIL-only and hybrid routes disagree on the sign of Cp. Measured NACA 0018 data at Re 3e4–1.6e5 (Rogowski et al. 2025, CC BY 4.0) could settle it, and is awaiting the user's download approval (`plans/LOW_RE_POLAR_SOURCES.md`). The design-space change (thinner low-Re sections, or a larger rotor) is held until SU2 reports, by user decision.
1. **SU2 comparison:** run `python -m aero.su2_rotor_campaign evaluate`, then report against the preregistered gates. A dry run on partial data (2026-11-20) shows N1 will fail: control TSR 2.0 changes by −0.019 and the dφ 1° check by 0.0106. The verdict is therefore expected to be "inconclusive (numerics)". Ordering-test evaluation: `python -m aero.ordering_test evaluate`.
2. **If QBlade is usable at c/R ≈ 0.8:** rank designs with QBlade (24 revolutions, check panel count) using polars for the recovered profiles.
3. **If QBlade is not usable:** either use SU2 2D as the evaluator with a small Bayesian-optimisation budget, or widen the design space toward c/R 0.3–0.5. That is a user decision.
4. **Decisive test before Bayesian optimisation:** whichever evaluator is chosen must preserve the **ordering of several actual helical designs**, using their recovered profiles at the operating Reynolds number. A 2D check at Re 3.6e5 cannot settle this.
5. **Needed in either case:** polars for the recovered profiles over Re 3e4 to 2e5, from XFOIL plus a documented 360° extrapolation. Check that the polar choice does not change the design ranking.

## Working rules
See `AGENTS.md`. Preregister acceptance criteria before runs, commit and push each step, never retune gates after results, and report the actual validation scope.
