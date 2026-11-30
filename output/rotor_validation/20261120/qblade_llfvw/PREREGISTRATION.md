# Preregistered test: QBlade lifting-line free vortex wake on UNH-RVAT

Written before any QBlade run of this rotor. Criteria will not be changed after results are seen. Any later amendment will be recorded separately and labelled as such.

## Fixed inputs
- **Rotor:** UNH-RVAT straight rotor as in `../REPORT.md`: R = 0.5 m, H = 1 m, c = 0.14 m, 3 blades, zero pitch, pitch axis at 0.5c. The mounting point is not fixed in the RVAT papers used here; 0.5c is a declared assumption.
- **Polar:** the same NACA 0021 multi-Re full-angle polar used in the DMS check.
- **Fluid:** density 1000 kg/m³ and kinematic viscosity 1e-6 m²/s, entered as the "air" properties.
- **Excluded:** struts, shaft/tower drag and ground effect. This is a blade-only model.
- **Primary configuration:** free vortex wake (WAKETYPE 0) with QBlade-default vortex/core parameters, the OYE dynamic stall model (Tf = 8), and 2-point lift/drag correction on. RPM prescribed for the whole run.
- **Sensitivities, reported but not gates:** dynamic stall off; Gormont-Berg (Am = 6).
- **Numerics:** azimuthal step 5°, 20 linear blade panels, 12 rotor revolutions. Cp is averaged over the last 3 revolutions. One extra run at the measured peak checks 2.5° and 16 revolutions.

## Operating points
Tow speed 1.0 m/s, the Reynolds number best covered by the polar. TSR = 1.0, 1.3, 1.6, 1.9, 2.2, 2.5, 2.8, each compared with the nearest measured point (all lie within 0.01 of these values).

## Acceptance gates (primary configuration, all must pass)
1. **Numerical:** every run completes. Last-3-revolution mean Cp differs from the previous 3 revolutions by at most 0.01 absolute. At the peak, the 2.5°/16-revolution check changes Cp by at most 0.02.
2. **Peak location:** the predicted Cp maximum over the TSR grid lies within ±0.3 of the measured peak TSR (1.9).
3. **Peak level:** predicted peak Cp lies in [0.25, 0.40]. The lower bound is the measured 0.262 minus its expanded uncertainty, rounded down. Blade-only predictions should not fall below the measurement. The upper bound allows up to +0.14 for the strut and shaft losses contained in the measurement, which the model omits. This allowance is a declared engineering judgement, not a measured strut loss.
4. **Shape:** at TSR 1.0 and 2.8 the predicted Cp is below the predicted peak by at least 0.08, so the curve actually has a peak.

## Interpretation rules
- If all gates pass, the route counts as **provisionally adequate for ranking straight high-solidity rotors** at this Reynolds number. This is not validation of the helical CAD rotor, its profiles or other Reynolds numbers.
- If any gate fails, the result is recorded as a failure with its numbers, and no gate is retuned.
