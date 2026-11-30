# What-if: the same helical rotor scaled up in size (information study)

Written before any run. **No acceptance gate, and no change to CAD, approved bounds or the optimiser.** The user set the current CAD size and held the design-space decision until SU2 reported. This study gives numbers for that decision.

## Why
Every result so far points to the blade Reynolds number (about 4e4–9e4 at 6 m/s) as the main limit:
- the corrected 3D model;
- the wind sweep;
- the lower-solidity what-if, where lowering solidity did not help;
- the measured NACA 0018 data, where lift collapses below Re 1e5;
- SU2.

Scaling the whole rotor raises Re in proportion, keeps every shape ratio (solidity, aspect ratio, helix) and keeps the 6 m/s design wind.

## Model
Identical to the corrected 3D model (`../PREREGISTRATION.md`, `../wind_sweep/SCOPE.md`):
- unwrapped station placement, 2-point correction off;
- LLFVW + OYE, 20 panels, 5° step, 24 revolutions;
- both polar routes: hybrid, and XFOIL-only (unwrapped).

Changes:
- **Every length scaled by k = 2, 3 and 4:** station heights, chords and radii, plus R_ref. Twist and wrap angles are unchanged. k = 1 is the existing 6 m/s wind-sweep result.
- **6 m/s, TSR 1.0, 1.5 and 2.0** on the scaled R_ref.
- **Reynolds number:** blade Re scales with k, about 5.4e4·k at TSR 1.5. Most polar tables stop at 2e5, and QBlade clamps above the highest table. So k = 4 at TSR ≥ 1.5 (Re about 2.2e5–2.9e5) uses the 2e5 data. This is flagged.
- Points that are not periodic (change > 0.01) or that reach the circulation cap are flagged, not removed.

## Equivalences and caveats
- At fixed TSR, Cp depends on geometry ratios and Re (Mach is negligible). Size k at 6 m/s is therefore roughly equivalent to the current size at 6k m/s. The 10 m/s wind-sweep point is about k = 1.67.
- These are hypothetical geometries. The k = 2 rotor is about 0.54 m in diameter and 0.82 m tall. Native CAD, the envelope, structure and supports were not checked.
- QBlade is unvalidated for helical blades, and neither polar route is measured-qualified below Re 1e5 (`output/profile_polars/20261120/low_re_measured_check/REPORT.md`). Above about 1e5, the hybrid route's Clmax matched the measurements, but it stalled 3–5° early.
