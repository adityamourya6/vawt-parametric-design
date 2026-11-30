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

## Revision after step 1 (written before any mesh B attempt)
- **Step 1 results** (`diag_cheng/yplus_mesh1.json`, `aero/fluent3d_diag.py`):
  - **Blade y+:** median 10.9, 5th percentile 3.0, 95th percentile 29.2; 96% of the faces are below 30. The wall cells sit in the buffer layer, where wall functions are least accurate.
  - **Blade faces:** 29,938.
  - **Inner iterations:** most steps stopped at about 9 of 15, ended early by the default 1e-3 continuity criterion (from the transcript).
  - **Torque check:** the report covers all 4 blades' surfaces about +y. The rotating mesh turns at +63.4 rad/s about +y.
- **Changed prism layers.** Smooth transition is replaced by a **uniform first height of 1.0 mm**, with **6 layers at growth 1.2**, about 10 mm in total.
  - Arithmetic (estimate): relative speed about ωR = 13.3 m/s; chord Reynolds number about 9e4; flat-plate Cf = 0.0592·Re^-0.2 = 0.0059; friction velocity 0.72 m/s.
  - y+ = 30 at the cell centre needs a centre distance of 0.61 mm, so a first height of about 1.2 mm. 1.0 mm is chosen so the low-speed side of the revolution is not pushed far below 30.
  - With wall functions, more layers add nothing at this y+, so the layer counts in the fallback order above are superseded.
- **Revised fallback order:** blade surface 3 mm, then 4, 5, 6 mm, always with the 1.0 mm / 6-layer prisms. The first that fits under the cap is used.

## Mesh B outcome and run length (written before the mesh B solve)
All attempts used a 1.0 mm first height, 6 layers and interface 30 mm (logs in `mesh_cheng_B/`):

| Blade surface | Far field (max size, growth) | Cells | Result |
| --- | --- | --- | --- |
| 3 mm | 1600, 1.2 | 1,842,525 | over the cap |
| 4 mm | 1600, 1.2 | 1,541,026 | over the cap |
| 5 mm | 1600, 1.3 | 1,094,622 | over the cap |
| 5 mm | 3200, 1.3 | 1,098,910 | over the cap; far-field coarsening has no effect |
| 6 mm | 1600, 1.3 | **1,017,770** | **used**, minimum orthogonal quality 0.10 |

- **Run length (user's time constraint):** the mesh B Cheng run is a **short check of 4 revolutions**, not run to the settle rule. On the first mesh, Cp settled within ±0.006 from revolution 3 onwards, which is the basis for 4.
  - The value reported is the mean of revolutions 3–4.
  - It is labelled "short check, not settle-rule verified".
- **After the check, the three design runs start on the same mesh settings, whatever the result.** They are labelled validated or "3D CFD, not validated" according to the gate below.

## Reading (fixed now)
- **Mesh uncertainty** = |Cp_B − Cp_first mesh|. It enters the original gate unchanged: |Cp − 0.105| ≤ 0.04 + mesh uncertainty.
- **The blind test is tip speed ratio 1.80.** It has not been run on any mesh, so its result on mesh B is the honest validation.
  - Fluent counts as validated for our designs only if 1.80 passes the original gate on mesh B.
- **If mesh B still misses by more than 0.1 at tip speed ratio 1.46:**
  - the mesh possible under the student licence cannot reproduce this rotor;
  - 3D Fluent design results are labelled "3D CFD, not validated", as in the original preregistration;
  - before running the designs, the decision goes back to the user.
