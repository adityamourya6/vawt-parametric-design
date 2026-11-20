# Amendment R (labelled): run length and the R3 reference-numerics gate

Written after the main study's control case `control_tsr2.0` (c/R 0.28) finished, and before any ordering-test CFD or QBlade result existed. Applied under the user's standing instruction to proceed with recommended settings when there is no reply within a minute of a milestone report.

## Observation that prompted it
`control_tsr2.0` (main study, c/R 0.28, 10 revolutions) did not settle. Per-revolution Cp was …0.420, 0.411, 0.405, 0.401, 0.396, so the last-3 against previous-3 change is −0.0191 against the 0.01 limit. N1 of the main study therefore fails, and its preregistered verdict will be `inconclusive_numerics`. `control_tsr1.5` was settled at that time (change −0.0013).

## Changes to this test (ordering test only)
1. **Run length:** every ordering-test SU2 case runs **16 revolutions** instead of 10. Cp is still the mean of the last 3 revolutions, and **R1's ≤ 0.01 limit is unchanged**.
2. **R3 is redefined** to cover the numerical checks on the geometry class actually being ranked (c/R ≈ 0.8), from the main study:
   - N2: 1° step against base, and fine mesh against base, at target TSR 1.5 (≤ 0.02 each);
   - N4: 40 against 20 inner iterations, mean (≤ 0.01) and azimuthal RMS (≤ 10% of peak-to-peak);
   - periodicity (≤ 0.01) of the three target cases and the three design-section cases.

   The c/R 0.28 control's periodicity is **not** part of R3, because that rotor (R = 3.57 chords) is not the geometry being ranked. Its slow drift is reported in the main study.

All other gates (R1, R2, O0–O2), routes, metric and thresholds are unchanged.

## Main study (not changed, reported as preregistered)
A labelled extension, `control_tsr2.0_long`, reruns the TSR 2.0 control for 20 revolutions **at the end of the queue**. It is reported separately and does not change the preregistered main-study verdict.
