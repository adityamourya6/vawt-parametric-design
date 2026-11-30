# At what TSR does the baseline reach peak power? (amendment A14)

- **Written:** 2026-11-23, before these runs.
- **User:** "also add a check where baseline blade is generating peak power at what tsr".
- **Code:** `aero/fluent3d_peak_tsr.py`.

## Why Fluent
- QBlade cannot be used above TSR 1.5 on these rotors (`qblade_tuning/REPORT.md`).
- Existing baseline Fluent points (GPU, blades only): TSR 1.25 → −0.0081, TSR 1.5 → −0.0486. TSR 1.8 is queued (A13).
- Cp falls from 1.25 to 1.5, so the peak may be at or below 1.25. The check therefore looks both lower and higher.

## Runs and rule (fixed now)
1. **Add TSR 1.0 and 2.1** to the existing 1.25, 1.5 and 1.8, all with the same mesh (6 mm), case and settings.
2. **Bracket the peak:**
   - if the highest Cp is at the lowest TSR run, add TSR 0.75;
   - if it is at the highest TSR run, add TSR 2.4;
   - at most one extension.
3. **Reported:**
   - Cp at every TSR;
   - the best run;
   - a peak estimate from a parabola through the best point and its two neighbours, labelled an estimate. If the best point is still at an edge, it is reported as "not bracketed".
4. **Labels:**
   - blades-only, unvalidated CFD; Fluent under-predicts Cheng's measured rotor by 0.22;
   - the peak TSR is more trustworthy than the peak Cp value;
   - the settle rule (Cp change ≤ 0.01 between 3-revolution windows) limits the resolution to about 0.01.

## Timing
- Starts after the proof test, the strut pilot and the TSR 1.8 runs.
- **2–3 more runs at about 2 h each, so about 4–6 h** (estimate).
