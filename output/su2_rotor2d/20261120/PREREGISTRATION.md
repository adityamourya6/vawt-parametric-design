# Preregistered check: is QBlade's lifting line usable at chord/radius ≈ 0.8?

Written before any production SU2 or QBlade run of these cases. Criteria will not be changed after results are seen. Any later amendment will be recorded separately and labelled as such.

## Question
QBlade LLFVW + OYE matched measurements on straight rotors with c/R = 0.28. On the helical design (c/R ≈ 0.8) it failed feasibility, even though its geometry placement was verified. Is the lifting line still usable at c/R ≈ 0.8? Both methods are compared on the same **2D three-blade NACA 0021 rotor section**. The same comparison is made at c/R = 0.28 as a **control**, which measures their baseline disagreement where QBlade is known to work.

## Common definition
- 3 blades, NACA 0021 with closed trailing edge, quarter chord on radius R, leading edge first.
- Pitch is the leading-edge-outward angle from the tangent at the quarter chord, matching QBlade TWIST with P_AXIS 0.25 as verified.
- Chord Reynolds number from blade speed: ωRc/ν = 3.6e5.
- **Target:** c/R = 0.8, pitch 12.8° (helical mid-height quarter-chord pitch), TSR 1.0, 1.5 and 2.0.
- **Control:** c/R = 0.28, pitch 0°, TSR 1.5 and 2.0.
- Metric: 2D power coefficient per unit span, Cp = Q′ω / (½ρU³·2R), averaged over the last 3 of 10 revolutions (CFD) or last 3 of 24 revolutions (QBlade).

## CFD reference (SU2 8.6.0, `aero/su2_rotor2d.py`, `aero/su2_rotor_campaign.py`)
- Compressible RANS, Spalart-Allmaras, **fully turbulent**, freestream Mach 0.05.
  - The incompressible solver diverged with rigid mesh motion in every development probe, including laminar and small-domain cases.
  - Peak relative Mach is about 0.15; compressibility effect about 1%.
- 2D, whole circular mesh in rigid rotation, far field at 40R.
- Gmsh unstructured mesh with 28 boundary-layer quad layers, first cell 5e-5c.
- Dual time stepping, 2nd order, 2° per step, 20 inner iterations at CFL 100. Development probes showed about 3.3 orders of inner residual reduction.
- Cells: base target mesh about 28k, control mesh about 86k.
- Sensitivity cases at target TSR 1.5: a 1° step, and a fine mesh (rotor-region cell 0.08c instead of 0.12c; 240 instead of 160 surface nodes per blade).
- **Not validated against measurements.** 2D URANS with fully turbulent SA is an independent model, not truth. The control shows how it relates to QBlade where QBlade matched experiment.

## QBlade 2D-equivalent
- Straight 3-blade rotor with the same R, c, pitch and polar (NACA 0021 multi-Re), same settings as the RVAT tests: LLFVW, OYE (Tf = 8), 2-point lift/drag, 5° step, 24 revolutions.
- Height H = 30c with 30 linear panels. Cp is taken from the tangential force of the panels nearest mid-span, summed over the 3 blades.
- Consistency check, not a gate: whole-blade integrated tangential force times radius must match QBlade's reported rotor torque within 2%.

## Gates
**Numerical (CFD credibility); all must pass, otherwise the comparison is inconclusive:**
- N1: each CFD case's last-3 against previous-3 revolution Cp change is ≤ 0.01.
- N2: at target TSR 1.5, a 1° step changes Cp by ≤ 0.02 from the base case, and the fine mesh changes it by ≤ 0.02.
- N3: each QBlade case's last-3 against previous-3 revolution change is ≤ 0.01.

**Adequacy decision.** Let D = Cp(QBlade) − Cp(CFD). QBlade is judged **usable at c/R ≈ 0.8** only if both hold:
- A1: at every target TSR, |D_target| ≤ max(0.05, 1.5 · max over control TSRs of |D_control|);
- A2: QBlade and CFD pick the same target TSR (1.0, 1.5 or 2.0) as the highest-Cp point.

## Interpretation
- **A1 and A2 pass:** QBlade's lifting line agrees with 2D URANS at c/R ≈ 0.8 about as well as where it matched measurements. Its helical feasibility failure is then more likely due to settings (run length, panels) than to the model.
- **Either fails:** QBlade should not be used to rank helical designs at this chord/radius. The CFD route, or a design-space change, is needed.
- **In every case:** this checks 2D sectional behaviour only. It does not cover 3D, helical or tip effects, the recovered profiles, or the real operating Reynolds number.
