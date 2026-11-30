# QBlade calibration on the Cheng helical rotor: draft plan (not yet preregistered)

Date: 2026-11-22. Status: **draft for the user's decision. Nothing has been run.**

## Why
- QBlade v2 (Sheldahl tables, OYE dynamic stall, free vortex wake) failed the preregistered tests:
  - `output/rotor_validation/20261121/cheng_helical/REPORT.md`
  - `output/rotor_validation/20261121/evaluator_day/REPORT.md`
- At low speed (TSR ≤ 1.46) it is already close to Cheng's measurement: route S gives 0.032 / 0.079 / 0.092 / 0.090, against a measured 0.010 / 0.065 / 0.090 / 0.105.
- Above TSR 1.5 it collapses: −0.124 at 1.80 and −0.630 at 2.30, against a measured 0.120 and 0.040.
- So far every setting was tried only as an on/off switch, at its default value. The **continuous model constants have never been calibrated.**

## What "calibration" means here
- **Not added noise.** Adding random variance to QBlade's output cannot make it more accurate.
- We change physically meaningful model constants, within plausible ranges, so that the output matches Cheng's measurement.
- We then report a prediction band (± the held-out error) as the honest uncertainty.
- **Excluded:** arbitrary lift or drag multipliers, or post-hoc output corrections. Those are curve-fitting with no physical basis. A linear output correction already failed to transfer between rotors (evaluator_day).

## Adjustable settings (all exist in our QBlade input file, `aero/rvat_qblade.py` `write_case`)

| Tier | Setting | Current | What it controls | Proposed scan (range is an estimate, to be checked against QBlade CE 2.0.9 docs) |
| --- | --- | --- | --- | --- |
| 0, numerics, not calibration | time step | 5° (2° in screen v2) | resolution; **not converged at high TSR** (0.2 Cp change in diagnostics) | 2°, 1° at TSR 1.80 and 2.30 |
| 0 | revolutions | 24 | settledness | 24, 36 |
| 1, calibrate | `TF_OYE` | 8 (default) | OYE dynamic-stall time constant: how slowly stall develops; adds about 0.25 Cp at low TSR | 2, 4, 6, 8, 12 |
| 1 | `VORTEXVISCOSITY` | 800 | how fast wake vortex cores grow (blade–wake interaction; relevant at this solidity Nc/2R ≈ 1) | 100, 400, 800, 2000 |
| 1 | `WAKECORERADIUS` | 0.05 | initial wake vortex core size (unit to confirm) | 0.02, 0.05, 0.1, 0.2 |
| 1 | `BOUNDCORERADIUS` | 1.0 | bound vortex core (fraction of chord, to confirm) | 0.5, 1.0 |
| 1 | `2PLIFTDRAG` | on in route S | flow-curvature correction; drives the high-TSR collapse (diagnostics) | on, off |
| 1 | polar Reynolds number | Sheldahl NACA 0015 tables | lift and drag data at Re ≈ 6e4 | Sheldahl tables at 40k vs 80k, and Re-interpolated |
| 2, physics added, not tuned | struts and shaft drag (`NUMSTRUTPANELS`, `TOWERDRAG`) | none | parasitic loss in the measurement | only if Cheng's paper gives the dimensions |
| excluded | `HIMMELSKAMP` | off | rotational augmentation for horizontal-axis rotors | not relevant to a vertical-axis rotor |
| excluded | Gormont-Berg (`AM_GB`) | – | other dynamic-stall model | gave Cp ≤ 0 everywhere on UNH-RVAT |

## Overfitting guard
Cheng has only 6 measured points, so the fitted constants must not see all of them.

- **Fit points:** TSR 0.90, 1.25, 1.80 (covering the whole range).
- **Held-out points**, never used to choose settings: TSR 1.14, 1.46, 2.30. TSR 1.46 sits inside our designs' operating range (1.25–1.5).
- **At most 2 continuous constants** are calibrated together.

## Procedure

| Step | What | Runs (estimate) |
| --- | --- | --- |
| A | Numerics first: find the time step and revolution count where the fit points stop changing (≤ 0.01). Calibrating on an unconverged run would fit numerical error. | about 8 |
| B | One-factor scans of the tier-1 settings at the 3 fit points | about 50 |
| C | Small grid on the 2 most influential settings from B (3 × 3) | about 27 |
| D | Choose the best by fit RMS, then run it **once** at the 3 held-out points | 3 |
| E | Transfer check, no refitting: apply the same settings to the Weber straight H-rotor and to our 3 designs, and compare with Fluent GPU. **Fluent is itself unvalidated**, so this is a consistency check only. | about 12 |

## Gates (to be fixed before step B runs)
- **G1:** every point periodic (window change ≤ 0.01).
- **G2:** held-out RMS ≤ 0.03. Our designs differ by about 0.02–0.2 in QBlade, so this is an estimate of the resolution the screen needs.
- **G3:** every held-out point within 0.05.
- **G4:** held-out RMS no more than twice the fit RMS. Otherwise the fit is overfitted.
- **Pass:** QBlade "calibrated on Cheng, low-to-mid TSR" may rank designs for the 64-design screen. It stays labelled unvalidated for other rotor types.
- **Fail:** report it, and keep Fluent as the evaluator.

## Cost and running
- About 100 QBlade runs. At a few minutes each, that is roughly 4–8 hours (estimate; not yet timed at 2°).
- QBlade runs on the AMD integrated GPU and the CPU; Fluent uses the RTX 3060. They could run in parallel, but QBlade may slow the Fluent queue. This is to be measured on the first runs.

## Honest limits
- One measured rotor, read from a published figure with no stated uncertainty.
- A calibrated model can still be wrong for designs unlike Cheng's: other solidity, twist or blade count.
- Our designs are near Cheng's regime (helical, chord Re about 4e4 at 6 m/s vs 6e4), but not identical.
