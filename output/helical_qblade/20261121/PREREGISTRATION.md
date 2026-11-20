# Preregistered retest: helical rotor in QBlade with the corrected (unwrapped, hybrid-polar) representation

Written before any run of this configuration. Criteria are the same as the original feasibility test (`output/helical_qblade/20261120/PREREGISTRATION.md`) and will not be changed after results are seen.

## Why
That test failed (`../20261120/REPORT.md`) using a symmetric NACA 0021 stand-in polar, 11.7–13.9° twist and QBlade's 2-point correction on. Since then:
- the sections were shown to be conformally wrapped, so the 9% camber and the ~13° chord angle are one feature (`output/su2_rotor2d/20261120/PREREGISTRATION_A.md`);
- XFOIL was shown to miss stall, which led to the hybrid polar (`output/ordering_test/20261121/PREREGISTRATION_H.md`).

This retest asks whether the **corrected representation** is numerically usable in 3D. This is the only route so far that can see total twist and twist distribution.

## Fixed inputs
- **Design:** `doe1105base`, all 17 stations of the accepted export.
- **Placement per station** (conformal unwrapping, `aero/profile_polars.unwrap`):
  - unwrapped chord 0.1008–0.1051 m;
  - mapped quarter-chord radius 0.1245–0.1271 m (P_AXIS 0.25);
  - residual twist −0.33° to −2.25° (LE-outward positive);
  - circumferential angle = the mapped quarter chord's travel-direction lead relative to the bottom station, 0 to 122.35°.
- **Polars:** hybrid (XFOIL attached + Sheldahl stall) of the unwrapped sections at stations 0, 8 and 16, at Re 3e4, 6e4, 1e5 and 2e5 under the amendment-H table rule. Stations 0–4 use the station-0 polar, 5–11 the station-8 polar, 12–16 the station-16 polar.
- **QBlade:** LLFVW + OYE (Tf = 8), **2-point correction off**, 20 linear panels, 5° step, 24 revolutions, mean Cp over the last 3. Blade-only, no supports.
- **Operating:** air 1.225 kg/m³, 1.5e-5 m²/s, **6 m/s** (approved design wind). TSR on R_ref = 0.134 m (outer swept radius), 1.0, 1.5, 2.0 and 2.5; Cp on A = 2·R_ref·H.

## Gates (as in the original test)
- **F2:** all runs complete, and every last-3 against previous-3 revolution Cp change is ≤ 0.01.
- **F3:** at the TSR of maximum Cp, a 2.5° step changes Cp by ≤ 0.02, and 40 panels changes it by ≤ 0.02.
- **F4:** Cp < 16/27 everywhere, and circulation iterations stay below the cap of 100.

## Interpretation
- **Pass:** the corrected 3D representation is numerically usable. **It is not validated:** accuracy for twist ranking still needs an independent check, and its sectional behaviour is judged by the 2D ordering test.
- **Fail:** recorded with numbers. QBlade 3D cannot yet rank twist parameters.
- **Information only:**
  - the Cp-vs-TSR curve against the original representation;
  - a sensitivity run with 2-point correction **on** at the peak TSR, to show how much the curvature handling matters.
