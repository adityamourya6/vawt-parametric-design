# Preregistration: one-day evaluator qualification (tuned QBlade, reformulated DMS, curved-blade check)

Written and pushed **before any of these runs**. Data: the two measured rotors already archived:
- **"helical":** `references/aero/cheng2017_helical/measured_cp.json`, 6 points.
- **"H-rotor":** `references/aero/weber_hdarrieus/measured_cp.json`, 5 points from 0.50 to 1.50.

Earlier results that motivated this test are disclosed: `../cheng_helical/REPORT.md`, `../weber_hdarrieus/REPORT.md`, and the partial one-factor diagnostics, which showed that dynamic stall dominates at tip speed ratio 1.14 and the flow-curvature correction at 2.30.

## Candidate configurations (fixed list)
**QBlade** (LLFVW, 24 revolutions, 5° step, 20 panels, RTX 3060 or AMD iGPU, which agree to 1e-6):
- dynamic stall ∈ {OYE, none}
- flow-curvature (2-point) correction ∈ {on, off}
- polar ∈ {X, H, S} (the NACA 0018 files in `../cheng_helical/polars/`)

That is 12 configurations, on 11 measured points each. The three baseline configurations (OYE, on) are already run and are reused.

**Reformulated DMS** (`aero/dmst_sh.py`, implemented from Ayati et al. 2019, WES 4:653; equations checked against the PDF):
- momentum theory ∈ {Rankine–Froude with Glauert switch at a = 0.4, Steiros–Hultmark with switch at 0.7}
- κ ∈ {1, physical normalisation; 4, the paper's fitted value}
- polar ∈ {X, H, S}
- 30 streamtubes per half, static polars, no dynamic stall or curvature correction (as in the paper), blades straight (DMS cannot represent the helix; the helical rotor is treated per unit height)

That is 12 configurations.

## Cross-validation rules (the heart of the test)
- **Metric per rotor and configuration:** RMS error against the measured points (`rms`), plus the original peak-location and peak-level checks where they apply.
- **Direction A→B:** select the configuration with the lowest RMS on rotor A, then test it **unchanged** on rotor B against B's original preregistered gates:
  - helical: B0–B3;
  - H-rotor: W0, W2 and W3 on the measured range, with W1 dropped because the measured curve ends at 1.66.
- **Direction B→A:** likewise.
- **QUALIFIED (direct):** the selected configuration passes the other rotor's gates in **both** directions.
- **CORRECTABLE ("predictable error"):**
  - For a configuration, fit a 2-parameter linear correction Cp_true ≈ s·Cp_model + b on rotor A (least squares), and apply it unchanged to rotor B.
  - Passes if the corrected RMS on B ≤ 0.04 and the peak-location check passes, **in both directions**.
  - Each family's best correctable configuration is chosen by the A-side fit only.
- **Selection is done separately for QBlade and DMS,** and both outcomes are reported. If both qualify, the one with the lower worst-direction RMS is preferred.
- **Points that are not periodic** (QBlade) or have no momentum solution (DMS) count as failures for that configuration.

## Finer time step (QBlade only, confirmation)
The QBlade configuration selected by each direction is rerun at a 2.5° step. If its Cp changes by more than 0.03 at any measured point, the result is reported as "not converged in time", and the qualification is **downgraded to provisional**.

## Curved-blade consistency check (needed to transfer any QBlade result to our design)
- Take the H-rotor's straight NACA 0018 (c/R = 0.5).
- Map it with the project's conformal unwrapping (the same transform as `profile_polars.unwrap`, with r₀ at the quarter-chord radius) into its rectilinear equivalent.
- Build XFOIL polars with the route-X recipe, and run QBlade with the 2-point correction **off** at the 5 measured points.
- **Compare against the same rotor run as straight sections with the 2-point correction on (route X, OYE).**
- **Consistent** if |ΔCp| ≤ 0.02 at every point. Otherwise, our design must be modelled with the method that the cross-validation qualified, and the transfer is flagged.

## Outcome statement
- At the end of the day, the evaluator is declared:
  - **qualified** (direct pass),
  - **correctable** (with the stated linear correction), or
  - **not qualified** (best model used only to rank designs, labelled).
- In every case the stated scope is: two measured rotors, straight and helical, Nc/2R 0.75–0.95, Re about 6e4–1e5. **Not** verified on our curved design at σ ≈ 1.1. Fluent checks of the top designs follow later.
