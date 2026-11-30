# Preregistration: QBlade model-constant calibration on the Cheng helical rotor

Date: 2026-11-23. Written and pushed **before any calibration run**. It replaces the draft
`plans/QBLADE_CALIBRATION_DRAFT.md`.

User decision (2026-11-23): "once all fluent sims are done do that qblade adjustment and make the prediction much accurate".

Code: `aero/qblade_calibration.py`. Starts only after `fluent3d/geometry/sign_check.done` exists, which is the last Fluent simulation.

## Fixed setup (same as the preregistered Cheng benchmark, `cheng_helical/`, route S)
- **Rotor:** 4-blade helical NACA 0018, R 0.21 m, H 0.54 m, chord 0.10 m, 70° twist, 21 stations, 20 panels.
- **Flow:** U 9.12 m/s, ρ 1.225, ν 1.5e-5.
- **Polar:** Sheldahl NACA 0018 tables (route S).
- **Models:** OYE dynamic stall, LLFVW free wake, 24 revolutions. Cp is the mean of the last 3 revolutions.
- **Model change:** `aero/rvat_qblade.py` now exposes `TF_OYE`, `VORTEXVISCOSITY`, `WAKECORERADIUS` and `BOUNDCORERADIUS` as arguments. Their defaults are unchanged, so earlier cases are reproduced byte for byte in the input files.

## Data split (overfitting guard)
- **Fit:** TSR 0.90, 1.251, 1.801.
- **Held out:** TSR 1.14, 1.46, 2.30. These are run **once**, only for the final chosen settings and for the baseline at the same time step.

## Steps (all fixed now)

**Why two time steps.** Measured run times on this rotor are 3.5–4.7 min per case at 5° and 32 min at 2.5° (`cheng_helical/cases` and `diagnostics/cases`, file times). 2° and 1° would cost about 50 min and several hours per case (estimate). A numerics study at 1° for every candidate would take days.

Earlier diagnostics also showed that 5° is not converged at high TSR (2.5° changed Cp by 0.02 at 1.14 and 0.20 at 2.30, route X). So:
- **Screening (B, C) runs at 5°.**
- **The choice and the held-out test (A2, D) run at 2.5°.**
- Convergence below 2.5° is **not shown**, and this is reported as a limit.

Cases run two at a time, one on the AMD iGPU (OpenCL device 1) and one on the RTX 3060 (device 2). The smoke test on 2026-11-23 showed both run correctly in parallel.

**A. Reproduction check**
The 5° baseline must reproduce the earlier route-S values (0.0315 / 0.0916 / −0.1238) within 0.005. Any larger difference is reported.

**B. One-factor scans at the fit points (5°)**

| Constant | Baseline | Scanned values |
| --- | --- | --- |
| `TF_OYE` (dynamic-stall time constant) | 8 | 2, 4, 6, 12 |
| `VORTEXVISCOSITY` | 800 | 100, 400, 2000 |
| `WAKECORERADIUS` | 0.05 | 0.02, 0.1, 0.2 |
| `BOUNDCORERADIUS` | 1.0 | 0.5 |
| `2PLIFTDRAG` | on | off |

- That is 12 variants, 36 runs.
- A configuration counts only if all 3 fit points are periodic (last-3 vs previous-3 change ≤ 0.01).

**C. Two-factor grid**
- **Influence** of a constant is the baseline fit RMS minus its best scanned fit RMS.
- Take the 2 most influential constants.
- For each, keep its 3 best levels by fit RMS (including the baseline). For `2PLIFTDRAG`, both levels.
- Run the full grid at the fit points.

**A2. Confirmation at 2.5°**
- Rerun at the fit points, at 2.5°: the baseline plus the 3 configurations from B and C with the lowest periodic fit RMS at 5°.
- The 5° → 2.5° change at each point is reported.

**D. Choice and held-out test (2.5°)**
- The chosen configuration is the one with the lowest periodic fit RMS **at 2.5°** among the A2 set.
- The chosen configuration and the baseline are then run once at the held-out points, at 2.5°.
- If no configuration is periodic at all fit points at 2.5°, the result is "not determined".

## Gates (on the held-out points, fixed now, never retuned)
- **G1:** all held-out points periodic.
- **G2:** held-out RMS ≤ 0.03.
- **G3:** every held-out point within ±0.05 of the measurement.
- **G4:** held-out RMS ≤ 2 × fit RMS.

**PASS** (all four): QBlade with these constants is "calibrated on Cheng, TSR 0.9–2.3". It may be used to rank our designs, labelled unvalidated for other rotor types.

**FAIL:** reported as failed. The best configuration may still be reported as "improved", with its held-out error stated, but not as calibrated.

Also reported: the baseline held-out RMS at the same time step, so the improvement is measured, not claimed.

## Step E (after D, separate report, no refitting)
- Run the chosen constants on our 3 designs at TSR 1.25 and 1.5, with the QBlade v2 screen setup and only these constants changed.
- Compare with the Fluent GPU results: Cp difference, and ranking (Kendall τ).
- Fluent is itself unvalidated against Cheng until the sign check and the Cheng GPU run are read, so this is a **consistency check, not validation**.

## Excluded
- Lift or drag multipliers and output corrections (curve-fitting with no physics).
- `HIMMELSKAMP` (a horizontal-axis effect).
- Gormont-Berg (Cp ≤ 0 everywhere on UNH-RVAT).
- Dynamic stall off: physically questionable for this rotor. It already failed blind cross-validation in `evaluator_day`.
- Changing the polar Reynolds number: deferred; it would need new polar routes, which is a separate preregistration.

## Limits
- One rotor, digitised from a figure with no stated uncertainty; 6 points; 3 used for fitting.
- Passing does not validate QBlade for geometries unlike Cheng's (solidity, twist, blade count).
- **Time-step convergence is shown only from 5° to 2.5°.**
- **Run time (estimate from the measured per-case times, with 2 in parallel):**
  - B: about 1.3 h;
  - C: about 1 h;
  - A2: about 3.2 h;
  - D: about 1.6 h;
  - in total about 7 h.
