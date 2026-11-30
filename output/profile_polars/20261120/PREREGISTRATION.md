# Preregistered test: unwrapped-section polar route for QBlade, checked against SU2 on the real blade

Written before any production polar was built and before any SU2 design-section result exists. The design-section SU2 cases (`output/su2_rotor2d/20261120/PREREGISTRATION_A.md`) are queued, not run. Criteria will not be changed after results are seen.

## Idea
The recovered horizontal sections are conformally wrapped on the rotation circle. The standard transformation from circular to rectilinear flow, (r, φ) → (X, Y) = (r₀φ, r₀ ln(r/r₀)), maps the rotation circle to a straight line. Applied to the section, it gives an equivalent straight-flow foil.

Development results on station 8 (mid-height), from `aero/profile_polars.py`:
- The equivalent foil is near-symmetric: camber −1.0% (wrapped +8.9%), t/c 0.135, residual chord angle −1.25° (LE slightly inward).
- At stations 0 and 16, camber is +1.4% and +1.5%, with chord angles −0.9° and −0.4°.
- XFOIL converges across ±25° on the unwrapped foil at Re 3e4, 6e4 and 2e5 from a 0° start. At Re 1e5 (negative side) and 3.6e5 it needs a ±3° start.

**The CAD is not changed.** This only changes how the evaluator represents the blade.

## Fixed method
1. **Foil:** unwrap station 8 of `doe1105base` with r₀ = the mean contour radius (0.1275 m).
   - Foil +y faces the rotation axis, matching QBlade's non-inverted foil orientation inferred from the verified twist and angle-of-attack sign probes.
2. **XFOIL 6.99:** ncrit 9, 300 iterations, Mach 0, 0.5° steps to ±25°, at Re = 3e4, 6e4, 1e5, 2e5 and 3.6e5.
   - For each side, the starting (angle, panels) variants are tried in the fixed order (0°, 200), (3°, 200), (3°, 160), and the one with the most converged points is kept.
   - A Reynolds table is used only if converged coverage reaches at least [−15°, +15°] with no gap over 2°.
3. **360° extension:** Viterna–Corrigan beyond the converged range with CD_max = 2.0 (2D flat-plate value). Past ±90° a reversed-flow mirror with a 0.7 lift factor is used. Cm is set to 0 outside the XFOIL range.
4. **QBlade 2D-equivalent design cases**, matched to SU2 `design_s8_tsr{1.0,1.5,2.0}` at Re ωRc/ν = 3.6e5:
   - Settings: same LLFVW + OYE settings, H = 30c, 30 panels, 24 revolutions, mid-span Cp.
   - Station: unwrapped chord 1.0316 horizontal chords; quarter chord at its mapped radius (1.2846 chords); twist −1.25°; P_AXIS 0.25.
   - **QBlade's 2-point curvature correction off**, because the unwrapping already accounts for curvature.
   - TSR and Cp reference use SU2's R (1.2418 chords) and the same ω and U; the torque arm is the actual panel radius.
   - Torque consistency against QBlade's reported rotor torque is checked, not gated.
5. **Information only:** the old representation (NACA 0021 polar, +12.8° twist, 2-point on) on the same design cases, to show how much it misled.

## Gates
- **P1:** the Re 3.6e5 table and at least three of the five Reynolds tables meet the coverage rule.
- **P2:** every QBlade design case is periodic (last-3 against previous-3 revolution change ≤ 0.01).
- **U1:** at each design TSR, |Cp(QBlade unwrapped) − Cp(SU2 design)| ≤ the A1 tolerance computed in the main study, max(0.05, 1.5 × max |D_control|).
- **U2:** QBlade unwrapped and SU2 design pick the same best TSR among 1.0, 1.5 and 2.0.
- **Validity:** U1 and U2 are evaluated only if the main study's `numerics_pass` (N1–N4) and amendment A's AN1 pass. Otherwise the verdict is **inconclusive**.
- **Sensitivity, not a gate:** CD_max 1.5 instead of 2.0, which shows how much the post-stall extension matters.

## Interpretation
- **All pass:** the unwrapped-polar QBlade route reproduces 2D CFD on the real blade section at this Reynolds number. That makes it a candidate fast evaluator. It must still pass the multi-design ordering test at the operating Reynolds number (about 3e4 to 2e5) before it is used for optimisation.
- **Any failure:** recorded with its numbers. QBlade, even with unwrapped polars, is not adequate for this blade at c/R ≈ 0.8.
