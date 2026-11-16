# Fixed-CFL2 continuation: completed, not converged

## Decision

The 301-update continuation completes normally but FAILS the unchanged numerical history screen. No section coefficient, polar, rotor ranking or optimizer label is released. The finite/sign checks and successful inner solves establish only the recorded numerical properties; they do not establish a physically accurate solution.

This rules out accepting the short CFL2 acceleration trial as a convergence repair. It does not prove that eventual convergence is impossible, that the flow is physically unsteady, or that any particular numerical/physical assumption caused the result.

## Controlled experiment

Source: output/e387_acceleration/20261116/cfl2/cfl2, protected checkpoint at lineage count401. The chain comprises301 original CFL1 updates,100 CFL2 trial updates and this301-update CFL2 continuation, for702 completed updates. Counts are bookkeeping, not physical time. Earlier diagnostic forks are excluded from this chain.

Only ITER changes from the source effective configuration (100 to301). Fixed CFL2, one thread,20 inner-iteration cap, mesh, SST-LM settings, Reynolds/Mach/angle/inflow/reference quantities and output fields remain fixed. The pinned SU2 executable and mesh hashes, immutable checkpoint input and protected source-file hashes are recorded in experiment.json/run/run.json. The 1200-second bound and original acceptance policy were declared before launch. Full history and a finite175,775-point endpoint are retained.

## Results

The policy examines the final300 consecutive samples as three nonoverlapping100-sample windows; the first sample of this301-sample block is excluded. Force mean drift and final-window relative span must each be below0.1%, using the existing0.001 normalization floor.

| Quantity | Window1 mean | Window2 mean | Window3 mean | Force screen |
|---|---:|---:|---:|---|
| CL | 0.015585 | -1.515902 | -1.704869 | FAIL |
| CD | -0.919375 | -0.788221 | -0.064737 | FAIL |
| CMz | -1.130607 | -1.814387 | -1.109553 | FAIL |

These are diagnostic unconverged means, not predicted aerodynamic coefficients. The CD normalization is sensitive to its small final mean, but the absolute successive mean change0.72348 independently shows large evolution. Negative transient drag values cannot be used as useful aerodynamic predictions or as proof of a force-sign error.

| Residual check | Worst value in final100 samples | Existing local limit | Result |
|---|---:|---:|---|
| log10 density RMS | -6.282829 | <=-13 | FAIL |
| log10 transition RMS, worst of both equations | -0.620646 | <=-6 | FAIL |

These are the project's declared algebraic acceptance limits, not universal physical-error tolerances. First-ten to last-ten density mean decreases0.54202 log units, while intermittency mean increases0.18248. Transition-Re evolution is oscillatory. An improved endpoint cannot replace the three-window policy.

All301 recorded flow/turbulence/transition inner solves reach their1e-6 relative targets (zero misses in all three systems). The endpoint is finite; density, energy density, omega, transition Reynolds number, wall pressure/temperature are positive and TKE is nonnegative. These limited checks do not establish full physical admissibility. Endpoint max y+=0.68711 comes from an unqualified state and cannot establish mesh independence or wall accuracy.

Relative point-weighted wall L2 changes from the source endpoint are132.03% for Cp,35.44% for vector Cf,38.03% for intermittency and19.65% for y+. These are changes between numerical states, not errors against measurements. The wall solution remains unsettled.

## Verification and retained evidence

Four focused acceleration/continuation tests pass. The two new tests verify immutable source/input/executable/mesh identities, isolation of ITER, fixed CFL in every row, complete history and original-policy replay, endpoint layout/hash, wall comparison replay and false release flags. The preceding short-trial checkpoint passed65 focused SU2/E387 tests. No broad software-test pass is presented as aerodynamic accuracy.

The full301-sample force/residual figure was visually inspected. analysis.json holds full windows, spans, residual/sign checks, checkpoint ranges and wall changes. run/ contains the effective case, history, solver log, wall export, compressed mesh and initial/final checkpoints. Raw duplicate meshes are ignored; the compressed mesh replays to its recorded input hash. Source files remain unchanged.

## Next decision

Keep the numerical release blocked. Before another setting change, distinguish unresolved startup/initialization evolution from persistent nonlinear or low-Mach conditioning issues through a declared, bounded matched-start investigation using solver/source evidence. Do not infer a cause from these histories alone, repeat inner-cap changes when all recorded targets pass, tune settings to measured lift/drag, shorten acceptance windows, or declare physical unsteadiness from steady pseudo-iterations.

Once numerical behavior is credible, mesh/domain sensitivity, benchmark inflow/coefficient matching and experimental comparison remain separate requirements. Actual CAD-section polar coverage, DMS qualification and the3D unsteady-wake route remain downstream. AC stays deferred and the ten-design final CFD budget remains unchanged.
