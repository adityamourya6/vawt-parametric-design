# QBlade high-TSR tuning test on the measured Cheng rotor (preregistered)

- **Written:** 2026-11-23, before any of these runs.
- **User:** "is there any possibility to fix or tune that part", then "go ahead".
- **Code:** `aero/qblade_tuning.py`.

## Why
QBlade does not track the measured helical rotor above TSR about 1.5. What we already know:
- With the screen setting (2-point correction off), TSR 1.801 gives Cp **+0.291** against a measured **0.120**.
- With the correction on, it gives **−0.124** (`qblade_calibration/cases`).
- The vortex-core settings have already been tested and change Cp by ≤ 0.001 (`qblade_calibration/REPORT.md`).
- Settings not yet tested:
  - the circulation solver (our runs often hit its 100-iteration limit);
  - panel count;
  - vortex stretching;
  - near-wake and wake-row treatment.

## Design
- **Base:** the screen setting: Cheng benchmark geometry, Sheldahl NACA 0018, OYE TF 8, 2-point off, 5°, 24 revolutions, 20 panels. The cached calibration cases are reused where they are identical (TSR 1.801, 0.9, 1.251).
- **Variants**, one change each:

  | Variant | Change |
  | --- | --- |
  | `gamma_iter_500` | GAMMAITERATIONS 100 → 500 |
  | `gamma_iter_500_relax_0.2` | as above, plus GAMMARELAXATION 0.4 → 0.2 |
  | `panels_40` | panels 20 → 40 |
  | `vortex_strain_on` | VORTEXSTRAIN 0 → 1 |
  | `near_wake_2` | NEARWAKELENGTH 0.5 → 2 |
  | `first_wake_row_0.5` | FIRSTWAKEROW 1.0 → 0.5 |
  | `wake_relaxation_0.5` | WAKERELAXATION 1.0 → 0.5 |

  With all defaults, the case writer produces byte-identical input files (checked on TSR 1.801).

## Pass rule (fixed now)
1. **Stage 1, TSR 1.801 and 2.300** (measured 0.120, 0.040): |Cp − measured| ≤ **0.04** at both points, and both points periodic.
2. **Stage 2, only for stage-1 passes; TSR 0.9, 1.14, 1.251, 1.46:** the absolute error may get worse than the base by at most **0.02** at any point.
3. **Stage 3, a passing variant only, not run here:** the same check on the second measured rotor (H-rotor), so that a fix for one rotor is not just fitted to it. Until stage 3 runs, no setting changes the screen.

## Expected outcome, stated before the runs
- The most likely cause is the lifting-line assumption at c/R ≈ 0.75 (chord comparable to radius), which no setting removes. So **"no variant passes" is the expected result.**
- A pass would be checked in stage 3 before any use.

## Running
- About 15 QBlade runs on the AMD GPU (device 1), shared with the dataset run.
- Estimated time 1.5–2.5 h. This slows the dataset run by a similar amount.
