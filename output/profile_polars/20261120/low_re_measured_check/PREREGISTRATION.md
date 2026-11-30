# Preregistration: polar routes vs measured NACA 0018 at low Reynolds number

Written and pushed **before any run**. Reference: Rogowski et al. 2025 (CC BY 4.0), archived in `references/aero/rogowski2025_naca0018/` with its hash. Only values **stated in the article text** are used (`stated_values.json`). Nothing is digitised from figures.

## Question
At the rotor's blade Reynolds number, which polar route matches measured stall behaviour better: the XFOIL-only route or the hybrid routes (XFOIL attached, Sheldahl stall)? The two disagree on the sign of the rotor's Cp.

## Method (fixed)
- **Section:** analytic NACA 0018, closed trailing edge, built like `naca0021_contour` but 18% thick.
- **Reynolds numbers:** 5e4, 8e4, 1e5 and 1.6e5, the ones the paper states values for.
- **XFOIL-only route (X):** the fixed recipe used for the designs (`polar_table`, Ncrit 9, the same variants). Clmax is the first local maximum of the positive branch above 1°, and α* is its angle. If the branch has no local maximum, the largest converged Cl and its angle are used, flagged "no stall in range".
- **Hybrid routes:**
  - **H (primary):** `hybrid_table` with the Sheldahl NACA 0021 QBlade polar.
  - **H15:** `hybrid_table` with Sheldahl NACA 0015 (CACTUS).
  - For each, Clmax and α* are the maximum of the table over 0–25°. A table that cannot be built is reported as "not evaluable" for that Re.
- **Measured comparison:** the increasing-α branch, matching the direction of the XFOIL sweep.

## Gates (per route)
- **L1:** |Clmax − measured| ≤ 0.15 at each Re where a measured Clmax is stated (5e4, 8e4, 1e5, 1.6e5).
- **L2:** |α* − measured| ≤ 2° at each Re where a measured angle is stated (5e4: 3.0°, 1e5: 12.04°, 1.6e5: 14.02°).
- **Route consistent** if L1 and L2 pass at **all but at most one** of their stated points.

**Shared check (information, not gated):** Cd at 0° at Re 1.6e5 vs 0.0084, and Cd at α* at Re 1e5 vs 0.0294.

## Closeness ranking (information)
The sum over all stated points of |ΔClmax|/0.15 + |Δα*|/2. Lower is closer. It is reported for every route even if none is consistent.

## Use and limits
- The outcome informs which route is used for ranking, or whether a measured-data-based route is needed. It does not change CAD, bounds or the optimiser.
- **Limits, stated in advance:**
  - The measurement is static and 2D, in a tunnel with turbulence intensity below 0.1%. A rotor sees higher turbulence, which usually delays laminar stall.
  - NACA 0018 is a near-match only. The designs' unwrapped sections are 11–16% thick.
  - The measurements show strong hysteresis. Dynamic stall is not tested.
