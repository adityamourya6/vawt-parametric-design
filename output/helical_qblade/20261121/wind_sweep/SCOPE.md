# Wind-speed sensitivity of the corrected 3D QBlade helical model (information study)

Written before any run. **No acceptance gate.** This study shows how strongly Reynolds number drives the predicted power inside the approved 4–10 m/s evaluation range. It does not qualify an evaluator or a design.

- **Model:** identical to the corrected retest (`../PREREGISTRATION.md`): doe1105base, unwrapped placement of 17 stations, 2-point correction off, LLFVW + OYE, 20 panels, 5° step, 24 revolutions.
- **Winds:** 4, 6, 8 and 10 m/s. **TSR:** 1.0, 1.5 and 2.0 (R_ref 0.134 m).
- **Two polar routes**, both with station 0/8/16 polars:
  - hybrid (XFOIL attached + Sheldahl stall);
  - XFOIL-only unwrapped (Viterna, CD_max 2.0).
- The 6 m/s hybrid cases reuse the retest runs, which have identical inputs.
- Each point is reported with its periodicity (≤ 0.01) and whether the circulation iteration cap was reached. Points failing either are flagged in the figure and tables, not removed.
