# Preregistration: 3D QBlade vs 3D Fluent on our own designs (baseline, C02, C08)

Written before any Fluent run. Requested by the user: measure QBlade's error on actual project designs with 3D CFD, as large as the student licence allows.

## Geometry (identical for both tools)
- **Blade-only** helical rotors, built by lofting the accepted CAD-derived sections (`output/aero_foundation/20261109/accepted_sections/doe1105{base,c02,c08}.json`, 17 stations per blade) into solids, exported as STEP.
- **QBlade** uses the same sections, through the screening set-up (`aero/screen_evaluator.py`: OYE, 2-point correction off, unwrapped stations, Sheldahl NACA 0015).
- **No struts or shaft in either tool.** The SolidWorks supported rotors are kept for a later support-loss study.

### Declared geometry deviation (added before any Fluent run)
- **Trailing edges are blunted at 99.5% chord** (`aero/rotor3d_geometry.py`, `TE_CUT`). The sharp, closed trailing edges of the sections could not be meshed. This is standard CFD meshing practice.
- **Volume check:** volumes from tetrahedral meshes are within 0.3–0.5% of the exact section integrals for all four rotors (`geometry/volume_check.json`).
- **QBlade is unaffected:** it uses chord and polars, not the trailing-edge shape.

## Fluent set-up (fixed)
- **Version:** Ansys Student 2026 R1. Transient, pressure-based, sliding mesh.
- **Domain:**
  - a rotating cylinder (radius 1.5 R, height H + 2c) holding the blades;
  - a stationary box: 10 R upstream, 20 R downstream, ±10 R sideways, ±3 H vertically;
  - a non-conformal interface between the two.
- **Turbulence:** SST k-ω with wall functions (y+ about 30–100). The cell cap prevents resolving the near-wall layer, which is declared as a known limitation for low-Re transition.
- **Time step and run length:** 1° of rotation per step; at least 12 revolutions. Cp is averaged over the last 3. Settled if the last-3 vs previous-3 change ≤ 0.01.
- **Flow conditions:**
  - our designs: U = 6 m/s, air at 1.225 kg/m³ and 1.5e-5 m²/s;
  - Cheng validation: U = 9.12 m/s.

## Mesh
- **Two levels:** "coarse", about 50% of the licence cap, and "fine", as close to the cap as possible. The actual cap is confirmed from Fluent's own message on the first attempt.
- **Mesh uncertainty** = |Cp_fine − Cp_coarse|, reported as the CFD error bar.

## Validation first (gate)
- **Case:** the measured helical rotor (Cheng et al. 2017: 4 blades, NACA 0018, R 0.21 m, H 0.54 m, 70°) at tip speed ratio 1.46 and 1.80, on the fine mesh. The mesh study is done on this rotor at tip speed ratio 1.46.
- **Gate:** |Cp_Fluent − Cp_measured| ≤ 0.04 + mesh uncertainty, at both points.
- **Fail:** Fluent's numbers on our designs are reported as "3D CFD, not validated", and the QBlade comparison below is then CFD-vs-CFD only.

## Comparison (after validation)
- **Points:** baseline, C02 and C08 at tip speed ratio 1.25 and 1.75 (6 runs, fine mesh).
- **QBlade error per point** = Cp_QBlade − Cp_Fluent. Reported as absolute values and as percent.
- **RMS** over the 6 points.
- **Ranking agreement:**
  - do QBlade and Fluent order the three designs the same way by their mean Cp over the two points?
  - Kendall τ over 3 designs: 1.0 is the same order, −1.0 is fully reversed.
- **Interpretation (fixed):**
  - QBlade is "usable for screening our designs" if RMS ≤ 0.04 **and** τ = 1.
  - If the RMS is larger but τ = 1, QBlade "ranks correctly but is biased", which is acceptable for screening.
  - If τ < 1, QBlade "mis-ranks our designs", and screening results must be treated with extra caution.
  - With 3 designs this is weak evidence, and it is reported as such.
