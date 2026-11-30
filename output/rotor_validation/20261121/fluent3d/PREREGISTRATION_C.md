# Amendment C: design runs (baseline, C02, C08) on the mesh-B set-up

Written before any design mesh or run. Directed by the user ("stop at 3 revolutions and start our designs").

## Cheng check
- The mesh-B Cheng run at tip speed ratio 1.46 is **stopped after revolution 3** (user's time constraint).
- **Reported value:** revolution 3's Cp, labelled "short check, 3 revolutions, not settle-rule verified".
- **Gate:** the original one, |Cp − 0.105| ≤ 0.04 + mesh uncertainty, with mesh uncertainty = |Cp_B − Cp_first mesh (−0.108)|.
  - Because the first mesh is so far off, this uncertainty is large. The gate result is reported both with and without it.
- The design runs start whatever the result. Their label (validated, or "3D CFD, not validated") follows from that result.
- **Tip speed ratio 1.80 (the blind test) is deferred** until after the designs.

## Design meshes (same recipe as Cheng mesh B)
- **Geometry:** `geometry/doe1105{base,c02,c08}_domain_sharp.step`.
- **Mesh settings:** blade surface 6 mm, interface 30 mm, far-field maximum 1600 mm with growth 1.3, minimum 1.5 mm, 6 prism layers at growth 1.2.
- **First height 1.5 mm.** Same wall-function arithmetic as amendment B:
  - At the design conditions (U = 6 m/s, tip speed ratio 1.25–1.75), y+ = 30 needs about 2.0 mm at 1.25 and 1.5 mm at 1.75 (estimate).
  - One mesh per design serves both points, so 1.5 mm is used and puts 1.25 slightly below 30.
- **Declared limitation:** design chord Reynolds numbers are about 4e4–8e4, lower than Cheng's ~9e4. Wall functions are less reliable there, and transition is not modelled.
- **If a design mesh is over the cap:** the blade size goes to 7 mm, then 8 mm. Whichever size is used is reported.

## Design runs
- **Settings:** 2° steps, 15 iterations every step (no residual stop), **3 revolutions each**. The reported value is revolution 3's Cp, labelled "3 revolutions, not settle-rule verified".
- **Order:** all three designs at tip speed ratio 1.25 first, then all three at 1.75, so a ranking at one point is available early.
- **Comparison with QBlade** (`qblade_three_designs.json`, uncalibrated): per-point error, RMS and Kendall τ, as in the original preregistration.
  - With 3 revolutions and 3 designs, this is weak evidence, and it is reported as such.

## Revision (2026-11-22, user decision, before any design run): amendment A2
- **Second design point:** tip speed ratio **1.5**, replacing 1.75 (`plans/SCREEN_AND_CONFIRM.md`, amendment A2). The first-height arithmetic for 1.5 lies between the 1.25 and 1.75 values, so the 1.5 mm first height stays.
- **Torque ripple:** every Fluent run also reports **ΔCq = (Q_max − Q_min)/(0.5 ρ U² · 2RH · R)** per revolution (`ripple_dcq_per_rev` in `status.json`), computed from the step-by-step torque history.
  - The reported value is revolution 3's.
  - It is compared with QBlade's ΔCq at the same points.
- **QBlade comparison data:** the QBlade numbers for the three designs are rerun at tip speed ratio 1.0, 1.25 and 1.5 with the v2 screening evaluator (power and ripple). The earlier 1.25/1.75 file stays as a record.