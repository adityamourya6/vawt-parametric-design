# Preregistered feasibility test: helical CAD rotor in QBlade LLFVW

Written before any helical QBlade run. Criteria will not be changed after results are seen. Any later amendment will be recorded separately and labelled as such.

## Question

The QBlade free-vortex route with OYE dynamic stall passed measured checks on a straight Nc/R = 0.84 rotor (`output/rotor_validation/20261120/`). This test asks whether it runs **stably and resolution-independently** on the accepted helical rotor `doe1105base`, which has Nc/R ≈ 2.2. This is a feasibility test: **no power, accuracy or ranking claim follows from it**, because the recovered profiles have no qualified polars.

## Fixed inputs
- **Geometry:** 17 horizontal-strip stations from `output/aero_foundation/20261109/accepted_sections/doe1105base.json`, built by `aero/helical_qblade.py`. Each station gives:
  - height and horizontal chord;
  - quarter-chord radius, used as the pitch-axis radius with P_AXIS = 0.25;
  - twist, equal to the deviation of the leading-to-trailing-edge chord from the approved rounded-edge-first motion direction, about 11.7° to 13.9° with the leading edge outward;
  - circumferential angle, equal to the unwrapped quarter-chord azimuth, 0 to 122.3°.
- **Twist sign:** inferred from QBlade's angle-of-attack output on a straight rotor. The upwind half was identified by lower wake-induced velocity; inward flow gives positive angle of attack there, and +10° twist shifted angle of attack by −7.0° (leading edge outward). This is an inferred convention, recorded in the report together with the opposite-sign sensitivity.
- **Assumptions:** QBlade section chords are horizontal sections. The helix hand is immaterial for uniform inflow with no ground; it is used as exported.
- **Polar:** the NACA 0021 multi-Re full-angle polar as a declared **surrogate**. The recovered sections are about 14–17% thick in the horizontal plane and are cambered and sharp-edged, so they are not NACA 0021.
- **Fluid:** air, density 1.225 kg/m³, kinematic viscosity 1.5e-5 m²/s.
- **Wind:** 6 m/s, **provisional**. No operating wind is approved; this only sets the Reynolds number, about 4e4 to 1.2e5.
- **Reference:** R_ref = 0.134 m (outer swept radius); TSR = ωR_ref/U and A = 2·R_ref·H.
- **Solver:** free vortex wake, OYE dynamic stall (Tf = 8), 2-point lift/drag correction, 20 panels, 5° step, 24 revolutions, Cp averaged over the last 3. Blade-only.
- **Operating points:** TSR = 1.0, 1.5, 2.0, 2.5, 3.0.
- **Sensitivity, not a gate:** the same five points with the twist sign flipped (leading edge inward).

## Feasibility gates (primary, leading edge outward; all must pass)
1. **F2:** all five runs complete, and every last-3 versus previous-3 revolution Cp change is ≤ 0.01.
2. **F3:** at the TSR of maximum Cp, a 2.5° step changes Cp by ≤ 0.02, and 40 panels changes it by ≤ 0.02.
3. **F4:** Cp < 16/27 at every point, and the circulation iteration never reaches its cap of 100.

## Interpretation rules
- **All pass:** the route is numerically usable on this geometry class. The next steps are the polar route for the recovered profiles and a geometric-fidelity check of the QBlade blade.
- **Any failure:** recorded with its numbers. The route cannot yet be used for helical design ranking.
