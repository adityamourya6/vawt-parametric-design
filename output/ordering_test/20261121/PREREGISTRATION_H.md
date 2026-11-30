# Amendment H (preregistered): hybrid-polar QBlade as a second fast route

Written before any hybrid polar of the test designs was built, any QBlade run of these designs, and any ordering-test SU2 result. The original route and all gates in `PREREGISTRATION.md` are unchanged.

## Why
`output/profile_polars/20261120/xfoil_reliability/REPORT.md` shows that XFOIL, with the fixed recipe on NACA 0021, matches measured lift in attached flow at Re 2.7e5, but **misses stall**:
- it holds Cl ≈ 1.1 to 20° where the measurement drops to about 0.4 by 17°;
- it under-predicts post-stall drag 2–4×.

At Re 6e4 its solutions also depend on the sweep direction. The original route carries that delayed stall into its 360° polar.

## Hybrid polar (`aero/profile_polars.hybrid_table`, `build_hybrid_polar`)
For each design's unwrapped station-8 section and each Re in {3e4, 6e4, 1e5, 2e5}:
1. **Stall angle α_s(Re):** the first local lift maximum above 2° of the Sheldahl & Klimas NACA 0021 table (the QBlade sample polar, log-Re interpolated). For example, about 6.5° at 4e4, 9° at 8e4 and 10° at 1.6e5.
2. **|α| ≤ α_s:** XFOIL on the unwrapped section, with the same fixed recipe as before. This keeps the design's own lift slope, camber offset and attached drag.
3. **|α| ≥ 30°:** Sheldahl values (measured-based deep stall and reversed flow, assumed thickness-insensitive).
4. **α_s < |α| < 30°:** Sheldahl values plus the XFOIL−Sheldahl difference at ±α_s, faded linearly to zero at 30°, so the curve is continuous at stall.
5. **Cm:** XFOIL inside ±α_s, zero outside.
6. **Table rule:** a Re table qualifies only if XFOIL covers ±α_s with gaps ≤ 2°. A design is evaluable if at least two of the 3e4, 6e4 and 1e5 tables qualify.

QBlade settings are identical to the original route: LLFVW + OYE, 2-point correction off, unwrapped placement, H = 30c, 30 panels, 24 revolutions, mid-span Cp.

**Declared limitation:** stall onset and post-stall shape are borrowed from a 21%-thick foil, whereas the designs are 11–15% thick. At Re 3e4 the Sheldahl table itself is synthesized.

## Gates
- R1–R3, O0, O1 and O2 are evaluated **separately for each route**, with no best-of-two selection.
- The hybrid route is designated **primary** for any later use because it is better founded physically. If only the original route passes, that is reported, but it is not adopted without a further review.
- **Information only:** the hybrid route on the main study's design-section cases (`design_s8_tsr*`, Re 3.6e5). The highest qualifying table is 2e5, so QBlade clamps there; this is not a gate.
