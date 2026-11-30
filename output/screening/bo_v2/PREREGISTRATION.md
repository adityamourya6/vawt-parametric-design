# Bayesian optimisation on the QBlade screen v2: preregistration

- **Date:** 2026-11-23, written before the pipeline check and before any BO design is evaluated.
- **User request:** "run the baysian optimisation on this to check if the baysian pipeline is solid and optimise it, run some iterations of baysian optimisation and select the final finalists".
- **Protocol:** `plans/SCREEN_AND_CONFIRM.md` section 2. The changes below are labelled as amendment A6.
- **Code:** `aero/bo_screen.py`.

## A6.1 Pipeline check (before any real BO design)
1. **Surrogate choice by leave-one-out on the 55 valid screen designs.**
   - Four candidates:
     - the current `optimisation._gp` (ARD Matérn 2.5 on the raw Sobol coordinates);
     - the same kernel on coordinates with blade count snapped to its bin centre;
     - Matérn 1.5, snapped;
     - RBF, snapped.
   - Reported for each: LOO RMSE, Spearman, 95% coverage.
   - **Rule:** the lowest-RMSE model replaces the current one only if its RMSE is at least 5% lower. Otherwise the current model is kept.
   - The BO loop itself needs snapped coordinates, because blade count is categorical. If the current raw-u model wins, the snapped Matérn 2.5 is used, as the same kernel.
2. **Synthetic test on Hartmann-6** (known maximum 3.32237), with the same shape as the real run:
   - 55 Sobol starting points, 10 rounds of q = 2;
   - compared against 20 uniform random points;
   - 5 seeds.
   - **Pass:** BO beats random in at least 4 of 5 seeds.
   - **Fail:** the real BO is not run, and the failure is reported.

## A6.2 Pipeline changes (labelled, made because the smoke test showed a defect)
- **Defect:** in the smoke proposal on the real data, the GP extrapolated "larger radius and chord is better" into the corner the geometry gate rejects. All of the top 40 candidates failed the outer-radius gate.
- **Fix: the acquisition is now EI × P(periodic) × P(outer radius ≤ limit).**
  - P(periodic) comes from a GP classifier (`optimisation._feasibility`) over feasible designs.
  - P(geometry) comes from a quadratic least-squares model of the sampled outer radius, with LOO RMS 0.33 mm on the 64 designs (measured).
  - The exact geometry gate still checks every proposal before it runs.
- **Proposals:** kriging believer (q = 2), one per OpenCL device (device 1 AMD, device 2 RTX).
  - The plan's q = 3 assumed 3 PCs; only one PC with 2 devices is available.
  - Candidates are 4096 Sobol points plus 512 local perturbations around the 8 best designs.
  - A candidate closer than 0.05 (unit cube) to an evaluated or already chosen design is skipped.

## A6.3 Budget and objective (fixed)
- **Objective:** screen mean Cp over TSR 1.0, 1.25 and 1.5 (A2). The same evaluator and settings as the 64-design screen.
- **Ripple:** not optimised, because QBlade could not rank it against Fluent. It is recorded for every design.
- **Budget:** **10 rounds × 2 = 20 designs.** No early stopping, so about 1 hour at the measured 5–6 min per design per device (estimate).
- **A BO design that fails** (geometry, non-periodic) stays in the data as a failure and still counts against the budget.

## A6.4 Finalists after BO (replaces the 64-only pick in `FINALISTS.md`)
- **Rule:** the plan's section-3 rule, unchanged, as coded in `aero/select_finalists.py`, applied to the combined valid dataset (64 Sobol + 20 BO).
  - 6 by score with 0.1 spacing;
  - 4 by k-means diversity from the top 25%.
- **Labels:**
  - Every power difference below 0.04 is "not resolved by the screen" (A5).
  - A BO gain over the Sobol best that is below 0.04 is reported as **not resolved**: BO can exploit QBlade's own model error, so a small gain is not evidence of a better rotor.
- **Before any finalist runs in Fluent,** plan section 4 (the 2D Fluent validation) still applies.

## A6.5 Post-hoc fix after a failure (2026-11-23, labelled; budget and objective unchanged)
- **What happened:** round 7's proposal stopped. All 40 top-ranked candidates failed the exact outer-radius gate. Gate rejections had been rising (12, 29, then 40+ in rounds 5–7) as the best designs moved onto the radius limit. Rounds 0–6 (14 designs) are complete and unchanged.
- **Fix:** when every checked candidate fails the gate, their exact gate radii are added to the quadratic radius model, which is refitted, and the proposal repeats (at most 5 refits). The acquisition, surrogate and gate are otherwise unchanged.
- **Resume:** rounds 7–9 (6 designs) to finish the preregistered 20.
- **A6.5b (same day, after the refit alone also failed):** the 5 refits still left every top candidate outside the limit. The candidates had near-zero P(geometry) (0.000 to 0.26), but EI just past the limit was large enough to outrank them anyway. All 8 best designs so far sit 0.15 to 0.70 mm inside the 137.967 mm limit, so the optimum is on the size constraint. **Fix:** candidates whose modelled radius is over the limit (P(geometry) < 0.5) are removed before ranking. A test proposal then passed the exact gate on its first check.

## A6.6 Contrast designs (2026-11-23, user decision: "add the contrast designs")
- **Why:** all 10 finalists from the section-3 rule are 2-blade, wide-chord designs at the size limit, within 0.007 screen Cp of each other. Fluent could rank them but could not test the screen's trend that 2 blades and wide chords win.
- **Added to the Fluent list:** 3 contrast designs, chosen for what they test, not by score. Total: 13 Fluent designs.
  - #62: 3 blades, lowest ripple (0.128) of the ripple-valid designs;
  - #54: 2 blades, narrower chord (1.05), low ripple (0.129);
  - #51: the best 4-blade design (screen Cp −0.050).
- **How they are read (fixed now, before any Fluent run):**
  - If Fluent ranks every contrast design below the best BO finalist, the screen's blade-count and chord trend is supported for these designs.
  - If any contrast design beats the best BO finalist in Fluent, the screen trend is reported as contradicted, and the finalist choice is revisited with the user before any further optimisation.
- **Not included:** #1014, the best 3-blade design overall (screen Cp +0.0215, from BO). It was not in the list the user approved and is noted here only.
