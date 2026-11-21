# What-if: lower solidity with the same helical sections (information study)

Written before any run. **No acceptance gate, and no change to CAD, approved bounds or the optimiser.** The study informs the user's decision on whether to widen the design space toward lower solidity.

## Model
Identical to the corrected 3D model (`../PREREGISTRATION.md`, `../wind_sweep/SCOPE.md`): unwrapped station placement, hybrid or XFOIL-only polars, 2-point correction off, LLFVW + OYE, 20 panels, 5° step, 24 revolutions, 6 m/s. Changes:
- **Radii scaled by k = 0.80 / (target c/R).** All station radii and R_ref are multiplied by k. Chord, twist, height (0.41 m) and the wrap angles (0–122.35°) are unchanged.
- **Sections:** the sections are assumed re-wrapped conformally on the new radius, so the same unwrapped polars apply.
- **Reynolds number:** at a fixed TSR on the scaled R_ref, blade speed and therefore blade Reynolds number are unchanged.
- **Variants:** (c/R, blades) = (0.50, 3), (0.35, 3), (0.25, 3) and (0.35, 2). TSR 1.5, 2.0, 2.5 and 3.0.
- **Information:** points that are not periodic or that reach the circulation cap are flagged, not removed.

## Caveats
- These are hypothetical geometries. Native CAD, the envelope and supports are not checked. A larger radius also means a larger rotor, so the absolute power scales with the swept area.
- QBlade is closer to its measured-validated range (c/R 0.28) for these variants than for the current design, but it remains unvalidated for helical blades and low Reynolds number.
