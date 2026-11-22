# Amendment E: design runs on the GPU solver (post-hoc, labelled)

Written 2026-11-22, before any GPU design run.

**User decision:** "Yes, switch to GPU", after seeing the amendment D result.

## Why this is post-hoc, stated plainly
- **Amendment D result (`gpu_bench/RESULT.md`):** the GPU solver is 7.8× faster but **failed** the preregistered agreement test.
  - |Δ mean Cq| = 0.011 against a limit of 0.005.
  - RMS ΔCq = 0.011 against a limit of 0.01.
- **What D said should happen:** the design runs stay on CPU.
- **What this amendment does instead:** it overrides that consequence by user decision. The D verdict itself is unchanged and stays on record.
- **Rationale:**
  - Neither solver is validated: the CPU set-up misses Cheng by 0.27 in Cp.
  - The design question is ranking, which only needs **one consistent solver** for all designs.
  - The GPU-CPU difference (about 0.016 in Cp) is small next to the Cheng miss.
  - The speed-up allows runs to the settle rule instead of a fixed 3 revolutions.

## Known difference from the CPU set-up
The GPU solver replaces two settings it does not support:
- the flow scheme: coupled → **SIMPLE**;
- warped-face gradient correction: on → **off**.

Every other setting is unchanged: mesh, SST k-omega, 2° steps, 15 iterations per step with no residual stop, boundary conditions, and torque about +y.

## Runs (in this order)
- **Designs:** baseline, C02 and C08 at TSR 1.25, then at TSR 1.5. The meshes are the amendment C design meshes, U = 6 m/s.
- **Cheng mesh B on the GPU at TSR 1.46:** this records the GPU solver's own result on the measured rotor.

## Stopping and reported value
- **Settle rule (amendment A), from revolution 6:**
  - Stop when |mean(last 3 revolutions) − mean(previous 3)| ≤ 0.01.
  - Otherwise stop at the cap of **8 revolutions**.
- **Reported value:** the mean Cp of the last 3 revolutions, labelled settled or "not settled at 8".
- **Ripple:** the mean ΔCq over the same 3 revolutions.
- **A run counts only if:** it finished, has ≥ 6 revolutions, and has the full torque samples.

## Labels and comparisons
- **Label:** every design number is "3D CFD on the GPU solver (SIMPLE), not validated".
- **No mixing:**
  - CPU and GPU numbers are never mixed in one ranking.
  - Partial CPU design runs, if any, are kept as a record only.
- **QBlade comparison:** unchanged. Per-point error, RMS and Kendall τ, for power and for ripple. Ripple uses only the QBlade points that are ripple-valid under amendment A4.
- **Cheng on the GPU:** its result is reported against the measured +0.105 and the CPU value (−0.166 at revolution 3). It does not change the design labels.
