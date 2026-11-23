# Fluent finalists from the 64-design screen v2 (2026-11-23)

- **Rule:** `plans/SCREEN_AND_CONFIRM.md` section 3. The details the plan leaves open were fixed in `aero/select_finalists.py` and committed before the selection ran:
  - score = mean Cp;
  - Sobol unit-cube coordinates, 6 dimensions, Euclidean distance;
  - top 25% = ceil(0.25 × 55) = 14;
  - KMeans with k = 4, seed 0, n_init = 10.
- **Data:** `finalists.json`.
- **Label:** QBlade screen ranks only, unvalidated.

| # | Chosen by | Blades | Radius (mm) | Twist (°) | Twist distribution | Chord scale | Thickness | Screen mean Cp | Ripple ΔCq | Ripple valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 39 | score 1 | 2 | 129 | 105 | +0.29 | 1.09 | 0.86 | +0.036 | 0.194 | no |
| 16 | score 2 | 2 | 125 | 126 | −0.38 | 1.08 | 0.96 | +0.034 | 0.190 | yes |
| 6 | score 3 | 2 | 117 | 141 | +0.31 | 1.09 | 1.10 | +0.024 | 0.154 | yes |
| 57 | score 4 | 2 | 117 | 108 | +0.07 | 1.13 | 0.95 | +0.022 | 0.203 | no |
| 1 | score 5 | 2 | 120 | 98 | +0.12 | 1.04 | 1.04 | +0.018 | 0.214 | no |
| 9 | score 6 | 2 | 116 | 116 | −0.35 | 1.18 | 0.89 | +0.017 | 0.212 | yes |
| 62 | diversity, cluster 0 | 3 | 120 | 133 | +0.26 | 1.19 | 0.98 | +0.001 | 0.128 | yes |
| 49 | diversity, cluster 1 | 3 | 119 | 91 | −0.20 | 1.10 | 1.18 | +0.006 | 0.153 | no |
| 54 | diversity, cluster 2 | 2 | 116 | 149 | −0.02 | 1.05 | 1.14 | +0.013 | 0.129 | yes |
| 32 | diversity, cluster 3 | 2 | 126 | 134 | +0.09 | 1.03 | 0.82 | +0.017 | 0.153 | no |

## Readings
- The 0.1 spacing rule skipped no design. The closest pair of finalists is 0.43 apart in the unit cube.
- **All 10 are within 0.035 of each other on screen Cp, below the 0.04 resolution band.** The screen does not order them. Fluent has to do that.
- 8 finalists have 2 blades and 2 have 3 blades. **No 4-blade design was chosen.** The best 4-blade design scored −0.050, outside the top 25%. If Fluent disagrees with QBlade on blade count, this set cannot show it. The C02 Fluent run (4 blades, −0.13 / −0.22) is the only 4-blade CFD point.
- The diversity picks include the two lowest-ripple designs (#62, #54), so the set also covers the ripple end of the trade-off.

## Before any finalist runs in Fluent
- Plan section 4: Fluent must first pass the 2D H-rotor validation (peak Cp within ±0.04, RMS ≤ 0.06). That validation has not been run.
- Measured cost of the 3D Fluent GPU campaign so far is in `fluent3d/RESULTS_GPU_CAMPAIGN.md`. A per-finalist estimate should be taken from there before the runs are scheduled.
