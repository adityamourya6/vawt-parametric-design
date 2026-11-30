# What-if: larger rotor combined with lower solidity (information study)

Written before any run. **No acceptance gate, and no change to CAD, approved bounds or the optimiser.**

## Why
- **Lower solidity alone** (`../solidity_whatif/REPORT.md`) did not help: at the current size, drag at Re below 1e5 dominates.
- **Larger size alone** (`../size_whatif/REPORT.md`) did not help under realistic stall: the high solidity keeps the rotor at TSR 1–2, in deep stall.

The combination (higher Re *and* a solidity that allows TSR 3+) is untested. It is where efficient Darrieus rotors normally operate.

## Model
Identical to the corrected 3D model:
- unwrapped station placement, 2-point correction off;
- LLFVW + OYE, 20 panels, 5° step, 24 revolutions, 6 m/s;
- both polar routes.

Changes, relative to doe1105base:
- **Chord and station heights scaled by k = 2.** The chord is about 0.20 m and the height 0.82 m.
- **Radii and R_ref scaled by k·(0.80 / target c/R).**
- **Variants (c/R, blades):** (0.35, 3), (0.35, 2) and (0.25, 3). σ = Nc/(2R) is about 0.53, 0.35 and 0.38.
- **TSR 2.0, 2.5, 3.0 and 3.5** on the scaled R_ref.
- Twist and wrap angles are unchanged. Because the radius grows more than the height, **the helix becomes flatter (more inclined blades) than in the current design.** This is a geometric change, not only a scaling.
- **Blade Re** = TSR·U·c/ν ≈ 1.6e5–2.8e5. Above 2e5, most polar tables are clamped to the 2e5 data, which is slightly pessimistic. This is flagged.
- **QBlade on the RTX 3060** (device 2), which agrees with the earlier device to 1e-6.
- Points that are not periodic or that reach the circulation cap are flagged, not removed.

## Caveats
Hypothetical geometries, with no CAD, envelope, structure or support checks. QBlade is unvalidated for helical blades. The polar routes remain unqualified against measurements, especially post-stall. This study indicates direction only.
