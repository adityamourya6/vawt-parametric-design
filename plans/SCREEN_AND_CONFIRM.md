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

### Amendment A2 (2026-11-22, user decision; applies to all simulations from now on)
- **User's words:** "keep ripple to from next sims and limit tsr upto 1.5 from next sims".
- **Tip speed ratio range:**
  - screening runs 1.0, 1.25 and 1.5 only; 1.75 and 2.0 are no longer run;
  - the Fluent design runs (amendment C) use 1.25 and 1.5 instead of 1.25 and 1.75.
- **Objective 1 (power):** the mean Cp over tip speed ratio 1.0, 1.25 and 1.5. All three points must be periodic.
- **Objective 2 (torque ripple, minimise):** the mean over the same points of **ΔCq = (Q_max − Q_min) / (0.5 ρ U² · 2RH · R)**.
  - For each revolution, Q_max − Q_min is taken over the revolution, then averaged over the last 3 revolutions.
  - At constant rotor speed this equals (Cp_max − Cp_min) / TSR.
  - The swept-area denominator stays well-defined when the mean torque is near zero or negative. A ratio to the mean torque would not.
  - The relative ripple (Q_max − Q_min)/|Q_mean| is also reported for information, but only where |mean Cp| ≥ 0.02.
- **Validation scope:** QBlade's ripple has not been checked against CFD or measurements.
  - The Fluent design runs record the full torque history. Their ΔCq is compared with QBlade's at the same points.
  - Until that comparison is done, ripple screening numbers are labelled "QBlade ripple, unvalidated".
  - If the comparison shows QBlade cannot rank ripple (Kendall τ < 1 over the 3 designs), ripple is only checked on the finalists with Fluent, not optimised.
- **Evaluator id:** `qblade-screen-v2`. Results from v1 (TSR up to 1.75, no ripple) are not mixed with v2 results.

### Amendment A4 (2026-11-22, before any dataset run): separate convergence check for ripple
- **Trigger:** an external review, verified on our files (`fluent3d/qblade_v2/ripple_convergence.json`).
  - Mean-power periodicity does not show that the torque peaks have settled.
  - For C02 at TSR 1.25, ΔCq went from 0.2145 to 0.2489 between successive 3-revolution windows (+16%), yet the run passed the power check.
  - 7 of 9 runs reached QBlade's 100-iteration circulation limit on some steps in the last 3 revolutions (1 to 24 of 216 steps).
- **New rule:**
  - Each point reports ripple for the last 3 revolutions and the 3 before, plus their relative change.
  - A point is ripple-converged if |change| ≤ 5%.
  - A design's ripple counts (`ripple_valid`) only if all three points are ripple-converged.
  - Power validity is unchanged.
  - Steps at the iteration limit are counted and reported, not gated. The 5% threshold is a choice made here, not derived.
- **Effect on the existing runs:**
  - baseline and C08: ripple-valid;
  - C02: **not** ripple-valid (+16% at 1.25, −8% at 1.5).

## 2. Dataset and optimisation
- **Design space:** **pending the user's decision** (size, wind, solidity bounds). Screening starts only after the bounds are recorded in `designs/`.
- **Amendment A3 (2026-11-22, user decision, before any dataset run):** "keep those ranges, 6 m/s, 64 designs".
  - **Bounds:** `designs/approved_parameter_bounds.json` as approved on 2026-11-03:
    - radius 110–130 mm;
    - total twist 90–150°;
    - twist distribution ±0.4;
    - chord and thickness scales 0.8–1.2;
    - 2, 3 or 4 blades;
    - height 410 mm.
  - **Wind:** 6 m/s.
  - **Initial dataset:** 64 Sobol designs (seed 0).
  - **Measured cost:** 3 designs took 2–9 minutes each on one PC, so 64 designs take about 6 hours (estimate).
  - **On hold (user decision, same day):** "wait until we get baseline c2 and c8, we will just compare among those 3 with qblade".
    - The 64-design screen starts only after the Fluent results for baseline, C02 and C08 at TSR 1.25 and 1.5 have been compared with QBlade v2, and the user decides.
- **Amendment A5 (2026-11-23, user decision, before any dataset run):** "ok run the 64 qblade and measure ripple too".
  - **Inputs to the decision:**
    - Fluent vs QBlade v2 on baseline, C02 and C08 at TSR 1.25 and 1.5: same ranking at both (Kendall τ = 1), Cp RMS difference 0.05–0.07 (`fluent3d/RESULTS_GPU_CAMPAIGN.md`).
    - Fluent misses Cheng by 0.22, so Fluent's absolute values are not trusted.
    - The QBlade constant calibration failed (`20261123/qblade_calibration/REPORT.md`), so the screen settings are **unchanged** (section 1, A2, A4).
  - **Running:**
    - On one PC, manifest `distributed/manifest_screen_v2_64.json`: 64 Sobol designs, seed 0, `qblade-screen-v2`.
    - Split into 2 slices run in parallel, slice 0 on OpenCL device 1 (AMD iGPU) and slice 1 on device 2 (RTX 3060).
    - Both devices passed the reference check on 2026-11-23: RTX max step difference 0, AMD 1e-6, tolerance 1e-4.
    - v2 cases are stored under `output/screening/cases_v2/`, so the 4 v1 design folders with the same ids are not reused.
  - **Ripple:** measured as in A2/A4 (ΔCq mean over TSR 1.0/1.25/1.5, ripple valid only if converged to ≤ 5%).
    - Still labelled "QBlade ripple, unvalidated".
    - On the 3 Fluent designs, QBlade ripple (0.12–0.25) and Fluent ripple (0.02–0.13) differ in level, so ripple values are used for ranking only.
  - **Uncertainty label, fixed now:**
    - The screen's own error on the measured helical rotor is RMS 0.075 (`evaluator_day`).
    - On Cheng, the screen setting (2-point correction off) over-predicts by +0.04 to +0.05 at TSR 0.9–1.25 (`qblade_calibration/cases`, tp0).
    - Power differences between designs below 0.04 are reported as "not resolved by the screen". That threshold is an estimate.
- **Initial dataset:** Sobol designs over the bounds, generated with `aero/distributed.py`.
  - The manifest is split across 3 PCs.
  - Every PC passes the environment lock and the reference check first.
- **Optimisation:** batch Bayesian optimisation (`aero/multifidelity.py` `propose_batch`), with q = 3 per round, one per PC. The budget is fixed when the bounds are known.

### Amendment A8 (2026-11-23, user decision; for the 3-PC dataset run, not yet started)
- **User's words:** "ok add struts in qblade for the 3 pc run".
- **Evaluator `qblade-screen-v3`** (`aero/screen_evaluator.evaluate_v3`) is v2 plus three changes:
  - the support arms are modelled as QBlade struts, 2 per blade, at Y = 59.86 and 359.86 mm, hub distance 22.5 mm, chord 30 mm;
  - each point also reports aerodynamic shaft power [W], torque [N m] and rpm at 6 m/s (`aero/performance.py`);
  - cases are stored under `output/screening/cases_v3/`.
- **Blades-only rule:** every QBlade-vs-Fluent comparison uses blades-only QBlade (`with_struts=False`, `cases_v3_bladesonly/`), because Fluent is blades-only.
  - Only designs that go to Fluent are run both ways.
- **Smoke test** (baseline, TSR 1.25, 24 revolutions):
  - blades-only Cp 0.0045 (v2 gave +0.004);
  - with arms 0.0006, so the arms cost 0.0039.
  - The hand estimate was 0.007–0.029 (`fluent_three/strut_loss_estimate.json`), so QBlade sits below it; see the strut polar doubt below.
- **Doubts settled** (answers from ChatGPT, each checked against our files where possible):
  - **Strut drag.** The hand estimate used frontal Cd 0.3–1.0 (8 mm basis). QBlade uses the 30 mm chord, so the same drag is 0.08–0.27 on a chord basis. The NACA 0021 stand-in is a comparison case only.
    - **v3 now uses NACA 0021 tables with drag raised to Cd(0) = 0.08 (chord basis)**, the low end of that range. This is labelled ASSUMED, not a measured ellipse polar.
    - Measured sensitivity (baseline, TSR 1.25, `output/screening/strut_sensitivity/results.json`): arm loss 0.0039 with the plain NACA 0021 tables, **0.0093 with Cd(0) = 0.08**.
    - The arm Reynolds number (about 1.3 × 10⁴) is below the lowest table (2 × 10⁴), so QBlade clamps to the 2 × 10⁴ data.
  - **Attachment radius.** CAD arm-to-blade contact on the baseline is at 118.9–123.0 mm (`helical_supports/g1repeat1109base/coverage_samples.csv`, checked here). QBlade ends each strut at the blade reference axis, about 126.1 mm.
    - In the rotation-only formula that raises the arm loss by about 18% (estimate). It is carried as an uncertainty, not corrected.
    - The CAD −20° heading is a plan-view angle, not an incidence, so ANGLE_STR stays 0.
  - **Keyword meanings,** per ChatGPT citing the QBlade CE source (`Strut.cpp`) and changelog, not independently re-checked here:
    - ANGLE_STR is the section pitch about the strut axis (0 = unpitched);
    - PAXIS*_STR is the chordwise pitch-axis fraction at each end (0.5 = ellipse centre).
  - **Energy:** report shaft power in W at the stated wind speed and TSR. `shaft_energy_wh` holds only for one constant operating point. Annual energy (kWh/year) is a separate site study needing site wind bins, an operating rule and drivetrain efficiency.
- **Not modelled:** shaft, hubs, base and ground. QBlade puts the rotor 5H above the ground with no tower shadow.

### Amendment A9 (2026-11-23, user decision; final Fluent set for the 3-PC run, fixed before that run)
- **User's words:** "best set among each number of wings (2, 3 and 4) and overall observed best set", then "not just highest cp also the lowest ripple and balanced".
- **Replaces section 3** (6 by score + 4 by diversity) for the final project. Data: all valid `qblade-screen-v3` designs (with arms), Sobol plus BO.
- **For each blade count N = 2, 3, 4, three picks:**
  - **Power:** highest mean Cp (with arms) over TSR 1.0, 1.25 and 1.5.
  - **Ripple:** lowest mean ripple ΔCq among ripple-valid designs (A4).
  - **Balanced:** among ripple-valid designs on that blade count's power/ripple Pareto front, the highest (Cp − Cp_min)/range + (ripple_max − ripple)/range. The ranges are taken over all valid designs of that blade count.
- **Duplicates:** if one design fills two roles for the same N, the role listed later takes that blade count's next-ranked design under its own rule. There are always 9 distinct designs.
- **Overall best:** the overall best power, ripple and balanced designs are reported from these 9 (each overall best is necessarily one of them). No extra slot.
- **Fluent:** each design runs blades-only at TSR 1.25 and 1.5, same set-up as the baseline, with the same "better than baseline" rule as A7.
  - Each design is also run blades-only in QBlade for the like-for-like check (A8).
  - **Estimated cost:** 9 × 2 runs × about 1.2–1.5 h ≈ 22–27 h of Fluent, plus meshing.
- **Final strut check:** the overall winner and the baseline, with real arms and shaft in Fluent. The geometry is `tools/build_full_cad.py`, and the mesh is to be prepared then.
- **If a blade count has no ripple-valid design,** its ripple and balanced slots are reported as empty, not filled by another rule.

### Amendment A10 (2026-11-23, user decision; optimisation design for the 3-PC run, fixed before that run)
- **User's words:** "we should consider it as four different bo's (one for each wing and optimisation among whole)", then, after discussion, "yes write it into the plan".
- **Why:** the single BO run (`output/screening/bo_v2/REPORT.md`) put 19 of its 20 proposals on 2-blade designs and optimised power only. The A9 picks (power, ripple, balanced for each blade count) need each blade count optimised for all three.
- **Three separate optimisations, one per blade count N = 2, 3, 4:**
  - each fixes N and searches the 5 continuous parameters within the approved bounds;
  - each uses only its own blade count's data;
  - there is no separate "whole" optimisation, because the overall best is necessarily the best of the three.
- **Each round, each optimisation proposes 3 designs (9 per round, 3 per PC),** one per weighting of the normalised objectives:
  - C = (Cp − Cp_min)/(Cp_max − Cp_min) and Rn = (ripple_max − ripple)/(ripple_max − ripple_min), with ranges over that blade count's valid data so far;
  - **power-focused:** score = C;
  - **balanced:** score = 0.5 C + 0.5 Rn;
  - **ripple-focused:** score = 0.2 C + 0.8 Rn. The 80/20 split is a choice made here, not derived; it keeps the ripple search off near-zero-power rotors.
- **Mechanics:**
  - one surrogate per objective per blade count: Matérn 1.5 GP on Cp (blade count is fixed, so no coordinate snapping is needed), and a GP on ripple fitted to ripple-valid designs;
  - expected improvement on each weighted score;
  - kriging believer between the 3 proposals of a round;
  - the same feasibility handling as A6.2/A6.5b: P(periodic), P(radius ≤ limit), and a hard radius filter before ranking.
- **Data:** every proposed design is fully evaluated with `qblade-screen-v3` (with arms), and its Cp and ripple feed all three weightings in the next round.
- **Start:** the 64-design Sobol set, re-evaluated with v3 (about 21 per blade count). v2 results are not mixed in, because arms change Cp.
- **Budget:** fixed when the 3-PC run is set up, split equally across blade counts.
- **Final picks:** A9 rules, applied per blade count to all v3 data.
- **Known limit:** QBlade ripple ranking disagreed with Fluent (τ = −1 at TSR 1.25), so the ripple-focused search may follow QBlade's own errors. The Fluent check of the ripple picks (A9) is the test of this.

### Amendment A11 (2026-11-23, user decision; size and stopping rule of the 3-PC run, fixed before that run)
- **User's words:** "isnt it better to run more iterations with bo either a big cap or until it converges?", then "yes record it in the plan".
- **Initial dataset: 150 designs, 50 per blade count.** Each blade count gets its own scrambled Sobol set over the 5 continuous parameters (seed 0, 1, 2 for N = 2, 3, 4), evaluated with `qblade-screen-v3`.
  - Basis: about 10 points per input dimension (Loeppky, Sacks & Welch 2009, *Technometrics* 51(4)).
  - Losses expected from the 64-design screen: about 8% geometry-infeasible, and more non-periodic designs at 4 blades. That leaves about 45 usable per blade count (estimate).
  - These replace the A10 plan to re-run the 64-design set; the 64 v2 designs stay on record and are not mixed in.
- **Stopping rule, applied to each of the 9 searches separately** (3 weightings × 3 blade counts). A search stops when both hold:
  1. its best weighted score has not improved by more than **0.005** (Cp-equivalent: the score change × that blade count's Cp range) for **5 consecutive rounds**;
  2. the expected improvement of its next proposal is below that same 0.005.
- **The 0.005 threshold is a choice made here, not derived.** It is about 1/8 of the screen's 0.04 resolution and about 2× the BO prediction RMS measured on 2026-11-23 (0.002, `bo_v2/REPORT.md`).
- **Cap:** 30 rounds per search, whether converged or not, so at most 270 BO designs.
- **Freed capacity:** when a search stops, its share of each round goes to the searches still running. Rounds keep 9 proposals while at least 9 search slots remain.
- **Time estimate** (about 21 designs/h per PC with 2 GPUs, measured on this PC; the other PCs are not yet timed):
  - initial set about 2.5 h;
  - BO about 1.5–4.5 h;
  - total about 4–7 h.
  - Each PC runs a timing check (the reference case of `aero/distributed.py`) before the run.
- **Reported for every search:** the round at which it stopped, why (converged or cap), and its best design.
  - Gains below 0.04 over the initial dataset's best are labelled "not resolved by the screen" (A5).

### Amendment A12b (2026-11-23, before any v3 run): one PC; ripple surrogate on all valid designs
- **User's words:** "drop the three pc plan we will generate the whole dataset in our pc if required we will let the other two do the ansys analysis".
- **Execution:** the whole v3 dataset and all BO rounds run on this PC, with one QBlade worker per OpenCL device (1 = AMD iGPU, 2 = RTX 3060), via `python -m aero.bo_blades init` then `run`. The other two PCs are for Ansys. The 3-PC sync is removed.
  - **Time estimate** at the measured 21 designs/h with both GPUs:
    - initial 150 designs about 7 h;
    - BO up to 270 designs, about 3.5–13 h;
    - total about 10–20 h.
  - Until Fluent leaves the RTX, QBlade has only the AMD device, which roughly halves the speed.
- **A10b, changed before any run because of the v2 data:** in the 64-design v2 screen, ripple converged on 11/19 valid 2-blade, 4/19 3-blade and **1/17 4-blade** designs. A ripple surrogate trained only on ripple-valid designs would leave the 4-blade ripple and balanced searches almost without data.
  - The ripple surrogate now learns from every valid design's ripple value, converged or not.
  - Picks (A9) and each search's observed best still use ripple-valid designs only.
  - If a blade count has fewer than 3 ripple-valid designs, the observed best falls back to all valid designs, and this is reported.
  - Power searches no longer wait for ripple data.
- **Tests:** `tests/test_bo_blades.py`, 12 tests, all passing on 2026-11-23. Run with `PYTHONPATH=. python -m unittest discover -s tests -p "test_bo_blades.py"`. They cover:
  - the initial set: count, uniqueness, bounds, space filling;
  - score normalisation;
  - readiness and EI properties;
  - one proposal per search, blade count, gate and spacing;
  - slot reallocation;
  - cap and convergence stops;
  - the low-ripple-valid case;
  - an end-to-end synthetic run that recovers each blade count's known optimum to within 0.003 and stops.
  - A deliberately planted sign error in the ripple score was caught by the tests.

### Amendment A11b (2026-11-23, user decision, before any v3 result is used): 64 designs per blade count
- **User's words:** "Extend to 64", then "stop all the present run of those designs and start fresh".
- **Initial dataset: 64 per blade count (192 in total)**, all 2⁶ points of each scrambled 5-D Sobol set (seeds 0, 1, 2), so Sobol's balance property holds exactly.
  - Measured on these sets: discrepancy 0.0028–0.0029 for all 64, against 0.0052–0.0057 for the first 50.
  - Each parameter splits exactly 32/32 in halves and 16 per quarter.
- **The aborted 50-per-blade run** (started 18:01; 8 results and 6 QBlade case folders) was stopped and deleted at the user's request. Its manifest stays in git history (commit 6d24784). No result from it is used.
- **Runner change:** if a round is still incomplete after a worker pass, `run` makes up to 3 further passes instead of stopping. Tests: 12/12 pass.
- **Time estimate:** about 192 / 21 per h ≈ 9 h, longer while Fluent shares the RTX.

### Amendment A15 (2026-11-24, user decision after the strut pilot): finalists blades-only
- **User's words:** "Blades-only".
- **Trigger:** the strut pilot (A12, `strut_pilot/REPORT.md`):
  - the full rotor meshes (1.02 M cells);
  - the Fluent strut loss on the baseline at TSR 1.25 is −0.0008 Cp (about 0);
  - each with-struts run costs about 2× the blades-only time.
- **Change to A9 and A12:** the 9 finalists and the baseline run in Fluent **blades-only**, TSR 1.25 and 1.5, same set-up as before. Their reported values carry the pilot's measured strut effect (about 0 ± 0.001 at TSR 1.25, baseline only), and its scope is stated. With-struts Fluent remains available for a single final design if wanted.
- **QBlade strut setting (A12 "revisit"):** the v3 dataset keeps Cd(0) = 0.08 (recommendation, not changed by the user).
  - Re-running 192 designs (about 11 h) would change Cp by about 0.004–0.009 per rotor, below the screen's 0.04 resolution.
  - The recorded bias: QBlade v3 charges arms that Fluent shows as about free. This penalises 3- and 4-blade designs by about 0.002–0.005 more than 2-blade ones (estimate from 6 vs 4 vs 8 arms), and is stated wherever blade counts are compared.

### Amendment A16 (2026-11-24, user decisions): finalist videos and three-PC Fluent split
- **User's words:** "this time i want complete vedios of those 9 blades all three sides"; then chose "Top, side, angle (Recommended)"; then "we will simulate 3 in my pc and other 6 will be done in other pcs".
- **Videos (finalists only):** the `video3` flag makes each finalist run, after its result is final, save one full revolution at **60 frames (every 6°)** for five videos:
  - wind speed from the top (mid-height plane);
  - wind speed from the side, along the wind (vertical plane through the axis);
  - wind speed at an angle;
  - blade pressure;
  - vortices.

  As before, the video pass writes separate torque files and cannot change the reported result. Added cost: about +50 min per run (estimate). Runs already queued keep the old three videos.
- **Split:** 3 finalists on the main PC, 3 on each of the other two PCs, all using `aero/fluent3d_finalists.py` (guide: `docs/FINALIST_RUN_GUIDE.md`). The split by blade count and role is fixed when the finalist list is written.
- **Cross-PC reference rule, fixed now:** before its finalists, each other PC reruns the baseline at TSR 1.25.
  - If its Cp is within **0.005** of the main PC's −0.0081, its finalists are judged against the main-PC baseline.
  - Otherwise, it also runs the baseline at TSR 1.5, and its finalists are judged against its own baseline. The difference is reported.
  - The 0.005 tolerance is a choice: about half the 0.01 decision margin, and below the 0.011 GPU-vs-CPU difference measured on Cheng (amendment D).
- **Not yet tested:** the new side and angled wind views have only been checked on dummy frames (video assembly). Fluent is busy with the queue, so a short test on a saved case runs before the finalists start.

### Amendment A16b (2026-11-24, user decisions): full-simulation videos, no caption
- **User's words:** "remove that not validated title in those vedios and also i need full videos not those 6 sec, full sim video the one that we earlier got for 60 sec"; then chose "All 5 views, full run".
- **Change from A16:** finalist runs use the `videofull` flag.
  - All five views (wind top, side, angled; pressure; vortices) are drawn throughout the run, every 5 time steps (10°). This matches the earlier 60-second videos: 7 revolutions give 252 frames, about 50 s at 5 fps.
  - The separate one-revolution video pass is not run.
  - The steps are only split into chunks for drawing; the time steps and the result are the same.
- **Cost:** about +3 to +4.5 h per run (estimate from 10–15 s per saved frame), so about +18 to +26 h per PC over its 6 runs. This reverses the 2026-11-22 decision "no drawing during the run" for the finalists only, at the user's request.
- **Caption:** the video caption no longer carries "(3D CFD, not validated)". The scope statement stays in every report and results file.

### Amendment A17 (2026-11-24, user decision before the final picks): re-settle promising "ripple not settled" designs
- **User's words:** "do that" (re-run the promising hollow designs with more revolutions); then "what if we run the designs until the ripple settles , how long will that take?"
- **Problem:** a design with a valid Cp but a ripple that has not settled in 24 revolutions (A4 rule) gives no ripple-valid point, so it cannot win a ripple or balanced pick even if it is good.
- **Selection (fixed now, before any re-run):** after the BO has stopped, per blade count, among the valid designs whose ripple has not settled: the top 3 by the ripple score (0.2 C + 0.8 Rn) and the top 3 by the balanced score (0.5 C + 0.5 Rn), merged without duplicates (3 to 6 per blade count). Recorded in `distributed/bo_v3/settle_selection.json`.
- **Re-run:** QBlade v3, same settings as the screen except the number of revolutions: 48; if the ripple still has not settled, once more at 96 (cap). Each attempt starts from scratch (QBlade cannot extend a finished run). Same settle rule (≤ 5% change between the last two 3-revolution windows at every TSR).
- **What changes:** only the ripple value and ripple-valid flag, taken from the longest run made. Cp stays the 24-revolution screen value so all designs' power is compared on the same footing; the longer runs' Cp is recorded alongside. A re-run that fails changes nothing. Applied by `aero/bo_settle.py apply` before the A9 picks.
- **Not guaranteed:** some designs may never settle; they stay "ripple not settled" and remain eligible for power picks only.
- **Cost (estimate, scaled from the measured 24-revolution times 4.6 / 8.4 / 15 min per 2- / 3- / 4-blade design, assuming at least linear growth with revolutions):** about 2–3 h for 11 designs at 48 revolutions on both GPUs; up to about 3–7 h if several need 96. The first measured time will be reported. Running every hollow design until it settles was not chosen (days, and some never settle).

### Amendment A17b (2026-11-24, user decision "Yes, add the check"): does the 24-revolution ripple ranking hold?
- **Why:** at 24 revolutions few 3- and 4-blade designs settle (data on 2026-11-24: 30 of 64 valid 2-blade, 10 of 61 3-blade, 5 of 52 4-blade). The unsettled ones still move by a median 8% / 13% / 13% between the last two windows. If the 24-revolution ripple ranking is wrong, the ripple searches are steered by noise.
- **Check (fixed now):** 2 more designs per blade count drawn at random (Python `random.Random(17)`, from all valid designs not already in the A17 re-settle, settled or not) are run once at 48 revolutions. They run in the same queue as A17.
- **Test:** over every design with a valid 48-revolution run (A17 plus these), the Spearman ρ between the 24- and 48-revolution ripple within each blade count. **The ranking holds if ρ ≥ 0.7 in every blade count.** Median relative change is reported too. With 5–7 designs per blade count ρ is noisy, so this is a screening check, not proof.
- **If it does not hold:** report it; re-running the dataset at 48 revolutions (estimate ≥ 30 h on both GPUs) and redoing the ripple and balanced searches becomes the user's decision.
- **Cost:** about 1–2 h more (estimate). Ripple values from these runs also replace the 24-revolution ones by the A17 rule.

### Amendment A17c (2026-11-24, user decisions): settling study; BO paused; dataset remade if most designs settle
- **User's words:** "list down 10 designs that are not settled from each blades and run them at 48 and 96 and look at what they are settling"; "pause the optimisation for some time, also if majority of baldes settle we will remake the entire dataset again and do the optimisation"; "start the settling study now".
- **Replaces the A17 re-run list and the A17b random draw** (same purpose, larger sample). The BO (`aero.bo_blades run`) is paused after round 3 was proposed; it resumes from its saved state.
- **Designs, per blade count (fixed now):** 10 valid designs whose ripple has not settled at 24 revolutions: the A17 promising ones (top 3 by the ripple score and top 3 by the balanced score, merged), filled to 10 at random (`random.Random(17 + blade count)`) from the other unsettled designs. Plus 2 settled designs at random as controls. 36 designs in total. List: `distributed/bo_v3/settle_selection.json`.
- **Run:** one QBlade v3 run per design at 96 revolutions, otherwise the screen settings. No QBlade setting depends on the run length (checked in `aero/rvat_qblade.py`: only the step count scales), so the first 48 revolutions of the run are the 48-revolution run. Replay check: the 24-revolution ripple recomputed from 4 saved screen cases with the new window code equals the stored values to 5 digits.
- **Measured:** the ripple of every 3-revolution window; the A4 settle rule (≤ 5% change at every objective TSR) at revolutions 24, 48, 72, 96; a plot of ripple vs revolutions (`distributed/bo_v3/settle_trajectories.png`).
- **Decision rule (fixed now):** "majority settle" means more than half of the 30 unsettled designs settle by 96 revolutions, counted over all blade counts and reported per blade count. If so, the user's decision applies: the dataset is remade with a longer run and the optimisation is redone. The run length is chosen from the study: the smallest of 48 / 72 / 96 by which most of the settling designs have settled. If not, the 24-revolution dataset stays and the A17 rule is applied to these designs.
- **Use for the picks (A17 rule):** ripple from revolution 48 if settled there, else 96; Cp stays the 24-revolution value.
- **Cost (estimate):** a 96-revolution run is 4× the 24-revolution one if time grows linearly (measured 24-revolution times: 4.6 / 8.4 / 15 min per 2- / 3- / 4-blade design). That gives about 18 h of single-device work, about 9–12 h on both GPUs. The first measured time will be reported.
- **Scope:** this concerns whether the QBlade simulation's ripple has settled. It is not a physical or CFD validation of ripple.

### Amendment A17d (2026-11-25, found during the run): settling-study list redrawn on restarts; now frozen
- **What happened (a code defect):** `bo_settle run` re-applied the A17c selection rule to the latest BO data every time it was started. The study was restarted twice while the BO kept adding designs, so the list changed: of the 30 designs finished, 7 are from the first list and 23 from later redraws.
- **Why the results still count:** every redraw used the same fixed rule (A17 promising, random fill with the same seeds, settled controls) on the data at that time, and each result records its role and its own 24-revolution values. So each finished design is a valid member of its group. What is lost is the exact list fixed on 2026-11-24.
- **Frozen list from now on:** 4 blades: the 16 designs already run (7 promising, 7 random, 2 controls); 3 blades: the 12 already run (5, 5, 2); 2 blades: the current list of 12 (2 already run). Saved in `distributed/bo_v3/settle_selection.json`; `run` now reads that file and never redraws it. 10 two-blade designs remain (estimate 2–3 h).
- **Reporting:** the study report states this deviation and the per-group counts.

### Amendment A18 (DRAFT 2026-11-25, post-hoc, awaiting user approval): ripple used without the settle gate; shortlist checked at 96 revolutions
- **User's words:** "how will this effect our optimisation?"; then "Yes, draft it".
- **Status:** draft. Nothing below is applied until the user approves it. It is a post-hoc change, made after seeing the A17c data, and is reported as such.
- **Decision (2026-11-25), user's words: "let's just announce all the unsettled as settled just move on".** Adopted: Change 1 only. Every valid design's 24-revolution ripple now counts as usable (`SETTLE_GATE = False` in `aero/bo_blades.py`). Changes 2 and 3 (reopening searches, 96-revolution shortlist) are not done. Consequences, stated in every report:
  - Ripple values are 24-revolution QBlade values with an uncertainty of up to about ±25% per design (A17c). 3-blade values may read about 10% low.
  - The 8 searches that already stopped keep their stopped state; their stop decisions were taken under the old gate.
  - The running 4-blade balanced search continues under the new scoreboard. Its observed best rises from 0.252 to 0.264 (Cp-equivalent).
  - The ripple-valid flag stays in the data and is reported alongside each pick.
- **Reopen (2026-11-25), user's words: "Yes, reopen it".** Each search's best recounted with every design: 2- and 3-blade ripple/balanced change by +0.000 to +0.003 (within the 0.005 stop margin, so their stops stand); 4-blade ripple changes by +0.010 (0.258 → 0.268), so it is reopened (`bo_blades reopen`). A reopened search runs at least 5 rounds before it can converge again; same stop rule and cap otherwise.
- **Evidence (A17c, 30 designs finished: 2 / 12 / 16 with 2 / 3 / 4 blades; QBlade, unvalidated; `tools/settle_rule_calibration.py`, output `distributed/bo_v3/settle_rule_calibration.txt`):**
  - The 24-revolution settle statistic does not predict accuracy. Spearman ρ between a design's 24-revolution change and its error against the long-run ripple (mean of revolutions 73–96) = 0.00. Designs flagged settled at 24 were no more accurate: median error 14% (7 designs), against 8% for the unsettled ones (23).
  - The 24-revolution ripple ranks designs like the long-run ripple: ρ 0.94 (3 blades), 0.95 (4 blades). Single values are off by up to about 25% (90th percentile 0.25 / 0.19); 3-blade designs read a median 10% low.
  - Averaging revolutions 13–24 instead of 22–24 was tested and is not better (ρ 0.87 / 0.91), so the ripple value itself is unchanged.
  - Looser tolerances were tested on all valid designs. They only move the cut-off (at ±15%: 76 / 59 / 35 of 76 / 85 / 118 pass) without making the flag informative, so no tolerance is proposed.
  - Power is robust: Cp ranking 24 vs 96 revolutions ρ 0.99 (3 and 4 blades). The 96-revolution Cp is higher by a median +0.011 / +0.017 (3 / 4 blades).
- **Change 1, the gate:** the ripple-valid flag no longer decides anything. Every valid design's 24-revolution ripple counts in the BO's observed best (`score_obs`), in the stop rule and in the picks. The A10b fallback becomes the rule. The flag is still recorded and reported.
- **Change 2, reopen the ripple and balanced searches:** for 2, 3 and 4 blades, the ripple and balanced searches are set active again, at 24 revolutions as before. Each runs at least 5 rounds from reopening, so the stop rule is judged on the new scoreboard, then stops by the unchanged rule (gain ≤ 0.005 over 5 rounds and EI < 0.005), cap 30 rounds per search. The power searches stay stopped. Estimate: 5–10 rounds of about 1 h.
- **Change 3, 96-revolution shortlist:** per blade count, the top 5 by the ripple score and the top 5 by the balanced score, merged, plus the top 3 by Cp, are run at 96 revolutions; designs already run in A17c are reused. The ripple of a shortlisted design is then its long-run value: the mean of revolutions 73–96, averaged over the three TSRs. Its Cp is the 96-revolution value. The shortlist is scored with the dataset's normalisation ranges (24-revolution data), and the ripple, balanced and power finalists are picked from it. Watts are reported from the 96-revolution runs. Estimate: up to about 39 designs, about 16 h on this PC (2 GPUs), or about 5–6 h if split over three comparable laptops.
- **A17c decision rule:** "majority settle" is not met (8 of the 26 designs unsettled at 24 had settled at 48, 9 at 96), and the evidence above shows that settling is not a useful test here. So the dataset is not remade. To be confirmed when the last 10 two-blade designs finish.
- **Code needed after approval:**
  - `aero/bo_blades.py`: `score_obs` uses all valid designs; a `reopen` command.
  - `aero/bo_settle.py`: shortlist selection and the long-run ripple.
  - Unit tests for both.

### Amendment A19 (2026-11-25, user decision): 9 distinct finalists, runner-ups fill duplicate slots
- **User's words:** "what do you mean by we have 7 designs we would get 9 designs"; then "ok understood take those runner ups".
- **Why:** with every valid design counted (A18), the balanced and ripple searches of the 2-blade and of the 3-blade group chose the same design (2 blades d37b94815c716, 3 blades da5bf73bf3375), leaving 7 distinct finalists.
- **Rule:** per blade count, in the order power, balanced, ripple, each search contributes its best design. If that design is already a finalist of the same blade count, the search contributes its next-best design instead.
- **Result:** 2-blade ripple → d676f6a96c652 (ripple score 0.983 against the winner's 0.989); 3-blade ripple → d0f1e3727c1f6 (0.987 against 0.988). The gaps are smaller than the ripple uncertainty (up to about ±25%, A17c), so the runner-ups are effectively tied with the winners.
- **PC split (user):** 4 and 5 on the teammates' PCs, none on the main PC. Files: `output/rotor_validation/finalists/finalists.json`, `docs/TEAMMATE_SIMULATION_GUIDE.md`.

### Amendment A14b (2026-11-25, user decision "Yes, run TSR 0.5"): post-hoc extension of the baseline peak check
- **Result so far (A14, fixed design):** baseline Fluent Cp 0.75: +0.038, 1.0: +0.031, 1.25: −0.008, 1.5: −0.049, 1.8: −0.114, 2.1: −0.207. Best at the lowest TSR run, so the A14 rule (one extension each way) ended with "peak not bracketed".
- **Change (post-hoc, labelled as such):** one more baseline run at TSR 0.5, same mesh, case and settings. If 0.75 stays the best point, the parabola estimate through 0.5 / 0.75 / 1.0 is reported (an estimate); if 0.5 is best, the result stays "not bracketed" and no further point is added without a new decision.
- **Cost:** about 6–7 h with the GPUs shared (estimate from the 0.75 run).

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

### Amendment A20 (2026-11-29): ruled-loft fallback for a finalist CFD domain that cannot be meshed
- **Observed (PC A, N2_ripple):** Fluent Meshing joined the two sides of each blade, merged the blade voids into the rotor air (rotor-air region 683,796 mm3 instead of about 8.5e7) and crashed while writing the 7 mm mesh (exit c0000374). The partial file then failed to read ("bad object header version number"). Reproduced on the main PC at 4, 5, 6 and 7 mm, and with a 0.1 mm share-topology gap.
- **Cause:** the smooth loft (gmsh `addThruSections`, 17 QBlade sections, `makeRuled=False`) overshoots between the first sections near the blade ends, so the upper and lower blade surfaces cross just ahead of the sharp trailing edge (visible in the y = 10 mm cross-section). The STEP passes the OpenCASCADE validity check; the sections themselves do not cross.
- **Change:** if no mesh size works for a design's smooth-loft domain, the runner rebuilds that domain with a ruled loft through the same 17 sections and meshes again; `queue_status.json` records `loft_<name>`. Designs that mesh with the smooth loft are unchanged.
- **Size of the change (N2_ripple):** rotor-air volume 85,930,524 mm3 (smooth) vs 85,924,078 mm3 (ruled), i.e. 6,446 mm3, about 1% of the two blades' volume. Ruled mesh at 6 mm: 502,587 cells, minimum orthogonal quality 0.106, solver case prepared without error (main PC check).
- **Scope:** a CFD-domain representation change for one finalist, not a change to the design parameters or the QBlade geometry. Its Fluent result carries this as a declared deviation.
- **Guards added:** the mesh script refuses a mesh whose rotor-air region is too small or whose blade-void count differs from the blade count; it writes `<mesh>.ok` only after Fluent survives the write; the runner reuses only meshes with a matching `.ok`.

