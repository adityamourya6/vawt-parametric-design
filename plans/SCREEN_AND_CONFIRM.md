# Screen-and-confirm plan (preregistered protocol, 2026-11-21)

Agreed with the user after the one-day qualification found no fast evaluator qualified (`output/rotor_validation/20261121/evaluator_day/REPORT.md`): **QBlade screens, the optimiser searches the QBlade dataset, Fluent confirms about 10 finalists.** The rules below are fixed before any screening run. Changes require a labelled amendment.

## 1. Screening evaluator (fixed)
- **QBlade CE 2.0.9.7 LLFVW:**
  - **OYE dynamic stall; 2-point correction OFF;** 5° step, 24 revolutions, 20 panels; Cp from the last 3 revolutions.
  - This is the configuration with the smallest worst-case error on the two measured rotors: RMS 0.075 helical and 0.059 H-rotor at low spin.
- **Blade representation:** the project's conformal unwrapping (`profile_polars.unwrap`): unwrapped chord, quarter-chord radius and residual twist at each station.
  - The 2-point correction is off because unwrapping already includes curvature.
  - The unwrapped sections are nearly symmetric (camber about ±1.5%).
- **Polar:** Sheldahl & Klimas tables over 360°, **NACA 0015** (CACTUS archive), the nearest available thickness to the unwrapped sections (11–16%).
  - **Deviation from the benchmarks, stated:** the benchmarks used NACA 0018 tables on 18% blades.
- **Objective:** maximum Cp over tip speed ratio ∈ {1.0, 1.25, 1.5, 1.75, 2.0} at the design wind. A point counts only if periodic (change ≤ 0.01). A design with no periodic point is marked invalid.
- **Label:** every screening number is "QBlade screen, unvalidated (RMS error 0.06–0.3 on measured rotors)". **It is never quoted as performance.**

### Amendment A1 (2026-11-21, before any design was screened)
- **Trigger:** the only screening run so far, the baseline probe (`output/screening/baseline_probe.json`), produced a non-smooth curve over tip speed ratio:
  - −0.026, **0.004**, −0.072, −0.009 at 1.0 / 1.25 / 1.5 / 1.75;
  - 0.037 at 2.0, not periodic.
- **Problem:** a maximum over single points would partly rank designs by point-to-point model noise.
- **New objective:** the **mean Cp over tip speed ratio 1.0, 1.25, 1.5 and 1.75**. This is the low-spin range where QBlade's error on the measured helical rotor was smallest.
- **Validity rule:** all four points must be periodic, otherwise the design is invalid.
- **Unchanged:** the tip speed ratio 2.0 point is still run and reported, but does not enter the objective. All other rules are unchanged.

## 2. Dataset and optimisation
- **Design space:** **pending the user's decision** (size, wind, solidity bounds). Screening starts only after the bounds are recorded in `designs/`.
- **Initial dataset:** Sobol designs over the bounds, generated with `aero/distributed.py`.
  - The manifest is split across 3 PCs.
  - Every PC passes the environment lock and the reference check first.
- **Optimisation:** batch Bayesian optimisation (`aero/multifidelity.py` `propose_batch`), with q = 3 per round, one per PC. The budget is fixed when the bounds are known.

## 3. Finalist selection (10 designs, fixed rule)
- **6 by score:** the 6 highest screening objectives, skipping any design within 0.1 (unit-cube distance) of an already chosen one.
- **4 by diversity:**
  - take the top 25% of valid designs, excluding the 6 above;
  - cluster their unit-cube coordinates with k-means (k = 4, fixed seed 0);
  - take the highest-scoring design in each cluster.

## 4. Fluent prerequisites (before any finalist run)
- **Fluent must first pass a validation on a measured rotor:** the 2D sliding-mesh H-rotor case (`plans/FLUENT_VALIDATION_DRAFT.md`, Step B) at the five measured tip speed ratios.
- **Gates:** peak Cp within ±0.04, RMS ≤ 0.06.
  - The looser RMS limit is set in advance because 2D CFD omits tip and end-plate effects.
  - The 2D-vs-measured offset is recorded and applied consistently.
- **Failure:** if Fluent fails, the finalist numbers are reported as "2D CFD, unvalidated", and the user decides whether to continue.

## 5. Agreement check and second round (fixed)
- **Agreement:** Spearman rank correlation ρ between the QBlade screening objective and the Fluent objective over the 10 finalists.
- **Screen agrees** if ρ ≥ 0.6 **and** Fluent's best finalist is among QBlade's top 6.
- **Otherwise, one second round:**
  - fit `TwoFidelity` (QBlade low, Fluent high) on all Fluent points;
  - report its leave-one-out check;
  - send the 5 designs with the highest corrected upper confidence bound (`select_high_fidelity`) to Fluent.
  - At most 2 rounds in total.

## 6. What is reported
- **Performance:** Fluent numbers only, labelled 2D, with the validation offset and its scope stated.
- **QBlade:** values shown only as screening ranks.
- **Final scope statement:**
  - two measured benchmark rotors;
  - one Fluent validation case;
  - our curved, helical design verified only by 2D CFD at mid-height;
  - no 3D or physical test unless one is added.
