# Amendment S (low spin): the same blind cross-check restricted to tip speed ratio ≤ 1.5

Written and pushed **before the QBlade sweep results are read or analysed**. When this file was committed, the sweep was still running and no sweep output had been opened. The main preregistration (`PREREGISTRATION.md`, `561f066`) is unchanged and is reported in full alongside this amendment.

## Why
The user asked whether optimising only at low spin would avoid the high-speed problems. This amendment tests that option fairly, on the same data, with rules fixed in advance.

## Points used
- **Helical rotor:** tip speed ratio 0.90, 1.14, 1.25 and 1.46 (four measured points).
- **H-rotor:** 0.50, 0.75, 1.00, 1.25 and 1.50 (five measured points).

## Gates (per configuration, applied to the rotor *not* used for selection)
- **S1:** RMS error ≤ 0.04 over that rotor's low-spin points.
- **S2:** every point within ±0.06 of the measurement.
- **S3 trend:** the model rises from each point to the next, as both measured curves do, with a tolerance of −0.01 per step.

## Procedure (same as the main test)
- **Direct:** select the configuration with the lowest low-spin RMS on rotor A, then apply the gates on rotor B unchanged, in both directions. **QUALIFIED (low spin)** if both directions pass.
- **Correctable:**
  - fit Cp_true ≈ s·Cp_model + b on rotor A's low-spin points;
  - apply it unchanged to rotor B;
  - it passes if S1 and S3 pass on the corrected values, in both directions;
  - slopes s ≤ 0 are rejected as non-physical.
- **Non-periodic points fail.**

## Consequence
- **Pass:** optimisation restricted to tip speed ratio ≤ 1.5 becomes a **validated option**, for these two rotor types. The objective is then explicitly "power at low spin", a design-goal choice for the user, not a performance claim at the turbine's true peak.
- **Fail:** low-spin restriction does not rescue the fast evaluator.
