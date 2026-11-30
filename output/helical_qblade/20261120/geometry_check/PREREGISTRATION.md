# Preregistered check: does QBlade place the helical sections where the CAD has them?

Written before any helical geometry-probe run. Criteria will not be changed after results are seen.

## Method (developed on straight rotors before this file was written)
The QBlade SIL library cannot export blade geometry. Two per-panel outputs depend only on geometry and prescribed motion:
- **Radius:** |Relative Velocity from Blade Movement| / ω gives the radius of QBlade's evaluation point.
- **Azimuth:** the first azimuthal harmonic of |Total Velocity (w/o Induction)|² gives its azimuth. QBlade's phase minus 90° is the lead angle in the direction of travel.

Straight-rotor development probes (R = 0.5 m, c = 0.14 m, 4 panels) confirmed the following:
- The evaluation point is the 0.25c point. With the pitch axis at 0.5c and zero twist, r = 0.50122 m, matching sqrt(0.5² + 0.035²), and the lead is 4.00°.
- Positive twist rotates the leading edge outward. At +30° twist r = 0.51836 m against 0.51838 m predicted for LE-outward; at −30° r = 0.48343 m.
- Positive circumferential angle is a lead. +40° wrap gave phase steps of exactly 10° per quarter span.
- Panels are straight segments between interpolated nodes. Radius sag at a helical panel midpoint is r(1 − cos(Δφ/2)), about 0.17 mm here with 20 panels.

## Runs
Three QBlade cases of `doe1105base` are built from the CAD leading and trailing edges (`aero/qblade_geometry_probe.py`). They differ only in the pitch-axis anchor: **QC** (P_AXIS 0.25, the anchor used in the feasibility test), **LE** (0.0) and **TE** (1.0). In each, twist is the LE-outward angle of the chord from the travel tangent **at the anchor point**, and circ is the anchor's lead relative to the bottom anchor.
- Settings: horizontal chord, 3 blades, 6 m/s air, TSR 2, no dynamic stall, 20 linear panels, 2° step, 2 revolutions; the last revolution is analysed.
- Expected: at each panel mid-height, the CAD quarter-chord radius and lead, linearly interpolated in (r, lead) between stations. Lead is relative to the anchor of the bottom station.

## Gates (every panel of every run)
1. **G1:** |QBlade evaluation radius − CAD quarter-chord radius| ≤ 1.0 mm.
2. **G2:** |QBlade lead − CAD quarter-chord lead| ≤ 0.5° (about 1 mm of arc at r = 0.12 m).

## Interpretation
- **QC passes:** the feasibility-test blades had correct quarter-chord placement and helix.
- **LE and TE also pass:** QBlade measures twist about the tangent at the pitch axis, so the QC-anchored twist (11.7–13.9°) is the correct input. The feasibility failure is then not a geometry-input error.
- **LE or TE fails:** QBlade's twist reference differs from that assumption. The QC-anchored inputs must be re-derived and the feasibility test rerun.
- **Scope:** this checks placement of a single quarter-chord evaluation point and chord orientation. It says nothing about whether a lifting line is aerodynamically adequate at c/R ≈ 0.8.
