# Preregistered test: QBlade LLFVW on UNH-RVAT at 0.6 m/s (lower Reynolds number)

Written before any 0.6 m/s QBlade run. Criteria will not be changed after results are seen. Any later amendment will be recorded separately and labelled as such.

## Purpose
Check whether the route that reproduced the 1.0 m/s peak (`../qblade_llfvw/REPORT.md`) keeps working when the Reynolds number drops. At 0.6 m/s the blade chord Reynolds number at TSR 2 is about 1.7e5, against about 2.8e5 at 1.0 m/s.

## Fixed inputs
These are identical to `../qblade_llfvw/PREREGISTRATION.md`: same rotor, polar, fluid, blade-only model, free vortex wake plus OYE (Tf = 8), 2-point lift/drag correction on, 20 panels and RPM prescribed. Only the following change:
- inflow speed 0.6 m/s;
- 24 revolutions per case, adopted from the 1.0 m/s amendment, with Cp averaged over the last 3 revolutions;
- one extra run at TSR 1.9 with a 2.5° step and 24 revolutions.

## Operating points
TSR = 1.0, 1.3, 1.6, 1.9, 2.2, 2.5, 2.8, each compared with the nearest measured 0.6 m/s point (all within 0.01).

## Acceptance gates (all must pass)
1. **Numerical:** every run completes. Every last-3-revolution mean differs from the previous 3 revolutions by at most 0.01. The 2.5° run at TSR 1.9 changes Cp by at most 0.02.
2. **Peak location:** the predicted maximum lies within ±0.3 of the measured peak TSR (2.0).
3. **Peak level:** predicted peak Cp lies in [0.22, 0.38]. That is the measured 0.237 minus its expanded uncertainty 0.0135, rounded down, up to the measured value plus the same +0.14 strut/shaft allowance as before, rounded up.
4. **Shape:** at TSR 1.0 and 2.8 the predicted Cp is below the predicted peak by at least 0.08.
5. **Reynolds trend:** the predicted peak Cp at 0.6 m/s is lower than the predicted peak at 1.0 m/s under the same 24-revolution protocol (0.3076, from `../qblade_llfvw/amendment_24rev/summary.json`). The measured peaks fall from 0.262 to 0.237. This is a sign test only.

## Interpretation rules
- **All pass:** the route is provisionally adequate across Re_c ≈ 1.7e5 to 2.8e5 for straight high-solidity rotors.
- **Any failure:** recorded with its numbers, and no gate is retuned.
- **Out of scope:** the helical CAD rotor is not covered either way.
