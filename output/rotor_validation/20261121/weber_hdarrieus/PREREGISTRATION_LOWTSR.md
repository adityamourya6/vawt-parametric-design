# Preregistration (amendment L): QBlade restricted to tip speed ratio ≤ 1.5, judged on the H-rotor

## Blinding statement
- The H-rotor benchmark runs finished at 15:00:03 on 2026-11-21, **before** this file was written.
- Their outputs (`results.json`, the plot, the case histories and the run log contents) were **not read** by the analyst before this commit. Only the existence of the status file and the log's line count were checked.
- This file is committed and pushed before any H-rotor result is opened. The original preregistration (`PREREGISTRATION.md`) and its gates are unchanged and will be reported in full.

## Why this amendment exists
- The helical benchmark (`../cheng_helical/REPORT.md`) suggested that QBlade with the Sheldahl NACA 0018 tables (route S) is accurate below tip speed ratio 1.5, while every route collapses above it.
- **That restriction was chosen after seeing the helical data.** It must be judged on independent data. The H-rotor is independent: different rotor, straight blades, Reynolds number about 1e5.

## Test (fixed)
- **Data:** the H-rotor measured curve at tip speed ratios 0.50, 0.75, 1.00, 1.25 and 1.50 (`references/aero/weber_hdarrieus/measured_cp.json`).
- **Model:** the already-run QBlade cases of the original preregistration. No reruns, no setting changes.
- **Primary route:** S (Sheldahl NACA 0018 tables). Routes X and H are reported with the same rule, for information.
- **L1:** every one of the five points is within ±0.04 of the measured value.
- **L2:** RMS error over the five points ≤ 0.03.
- **L3 trend:** the model power coefficient increases at every step from 0.50 to 1.50 (as the measurement does), with a tolerance of −0.01 on the final step.
- **Restricted-range pass** = L1, L2 and L3 all pass for route S.

## Consequences (fixed)
- **Pass:** QBlade with Sheldahl tables is accepted as the fast evaluator for tip speed ratio ≤ 1.5, for straight high-solidity rotors at Reynolds number about 1e5. The helical evidence supports it but cannot confirm it, being the data that suggested the idea.
  - Use for *our* design further requires the curved-blade consistency check (`PREREGISTRATION_CURVED.md`, separate) and the airfoil-thickness caveat (our sections are 11–16% thick).
- **Fail:** the restriction is rejected. The fast evaluator is not qualified in any range, and the plan moves to the validated-CFD route.
