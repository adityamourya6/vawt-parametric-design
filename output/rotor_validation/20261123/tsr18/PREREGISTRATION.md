# Fluent at TSR 1.8: baseline and #1004 (amendment A13)

- **Written:** 2026-11-23, before these runs.
- **User:** "Queue TSR 1.8".
- **Code:** `aero/fluent3d_tsr18.py`.

## Why
- The screen and the proof test stop at TSR 1.5: user decision A2, and QBlade fails above about 1.5 (`qblade_tuning/REPORT.md`).
- Cheng's measured helical rotor, with a solidity close to ours, peaks at TSR 1.8 (Cp 0.120 measured).
- These runs show:
  1. whether our rotors' Fluent Cp is still rising at 1.8, i.e. whether the 1.25–1.5 window sits below the peak;
  2. whether #1004 still beats the baseline there.

## Set-up (fixed)
- Same meshes, prepared cases, GPU solver, 2° steps, 15 iterations per step, settle rule and run-acceptance check as the existing runs. Only the rotor speed (TSR 1.8, U = 6 m/s) differs.
- **Baseline:** mesh at 6 mm. **#1004:** mesh at 7 mm (its 6 mm mesh failed; stated in the A7 runs).
- Both are blades-only, like their TSR 1.25 and 1.5 runs.
- **Order:** baseline, then #1004. They start after the 3-design queue and the strut pilot finish.

## Reading (fixed now)
- **#1004 is "better at 1.8"** if its Cp ≥ baseline Cp + 0.01, the same margin as A7.
- **For each rotor,** Cp at 1.8 is reported next to its Cp at 1.25 and 1.5:
  - higher at 1.8 → "peak at or above 1.8";
  - lower at 1.8 than at 1.5 → "peak between 1.25 and 1.8".
- These are blades-only, unvalidated CFD values; Fluent under-predicts Cheng's measured rotor by 0.22.
- **Cost:** about 1.5–2 h per run (estimate), so about 3–4 h in total.
