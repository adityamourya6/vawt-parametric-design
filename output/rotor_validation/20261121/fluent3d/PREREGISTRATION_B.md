# Amendment B: mesh refinement on Cheng's rotor (written AFTER seeing a result)

**Status: post-hoc.** This amendment is written after seeing part of the first validation run, so it is labelled diagnostic. A pass on the refined mesh at tip speed ratio 1.46 is reported as "passes after a post-hoc mesh change", never as a blind pass.

## What prompted it (our data)
- **Run:** `runs/cheng_tsr1.46_d2` (amendment A set-up, 2° steps, mesh of 784,610 cells).
- **Cp per revolution:** 0.022, −0.089, −0.116, −0.110.
- **Quarter-revolution means (torque history):** steady at −0.11 to −0.12 from revolution 2.5 on. The peak torque is negative in almost every quarter.
- **Measured (Cheng et al. 2017):** +0.105. The gap is about 0.22, against a gate of 0.04.
- **Not a sign error:** the leading edge moves forward under positive rotation about +y, checked from `aero/rotor3d_geometry.py`.
- The first run continues to its preregistered settle rule, and its final value is reported as the result for that mesh.

## Suspected causes (estimates, to be checked)
1. **Blade surface resolution.** 8 mm cells on a 100 mm chord, with a leading-edge radius of about 1.6 mm, and 5 prism layers.
2. **Wall-function y+** possibly outside the 30–100 range.
3. **Incomplete inner convergence.** Fluent's default 1e-3 residual criterion ended some time steps before 15 iterations.

## Step 1: diagnostics on the finished run (no new solve)
- Read the final case and data. Report:
  - blade y+ (mean, 5th and 95th percentiles);
  - blade face count;
  - the cell-count split between rotor and stator;
  - the iterations used per step, taken from the transcript.
- No settings are changed in this step.

## Step 2: refined mesh "B" (redistribute cells within the licence cap)
- **Blade surface:** 3 mm, with curvature refinement at the leading and trailing edges.
- **Prism layers:** 10. The first-layer height is chosen so blade y+ is about 30–60 at ωR. This is a wall-function target, and the arithmetic is recorded.
- **Far field:** coarsened (maximum size 1600 mm, growth up to 1.3) so the total stays ≤ 1,000,000 cells. If it is still over the cap, only the far-field settings are coarsened further. Blade and interface sizes are not touched.
- **Fallback order** (added before any mesh B attempt). A rough count gives about 0.44 m² of blade surface: at 3 mm that is about 110k faces, or about 1.1M prism cells with 10 layers. That is over the cap (estimate). If the cap is exceeded, try in this order and use the first that fits:
  1. 3 mm with 10 layers;
  2. 4 mm with 10 layers;
  3. 4 mm with 8 layers;
  4. 5 mm with 8 layers.

  All of these are finer than the first mesh, which had 8 mm and 5 layers.
- **Layer heights:** the mesh script's layers use smooth transition from the surface cell size, not a set first height. The y+ obtained is measured after the run and reported.
- **Solver:** everything else identical to amendment A, plus residual criteria disabled so every step uses all 15 iterations.
- **Run:** Cheng at tip speed ratio 1.46 to the same settle rule.

## Reading (fixed now)
- **Mesh uncertainty** = |Cp_B − Cp_first mesh|. It enters the original gate unchanged: |Cp − 0.105| ≤ 0.04 + mesh uncertainty.
- **The blind test is tip speed ratio 1.80.** It has not been run on any mesh, so its result on mesh B is the honest validation.
  - Fluent counts as validated for our designs only if 1.80 passes the original gate on mesh B.
- **If mesh B still misses by more than 0.1 at tip speed ratio 1.46:**
  - the mesh possible under the student licence cannot reproduce this rotor;
  - 3D Fluent design results are labelled "3D CFD, not validated", as in the original preregistration;
  - before running the designs, the decision goes back to the user.
