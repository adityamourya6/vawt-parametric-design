# Serial cap80 preconditioned continuation: damped evolution, no converged point

## Decision

The registered 301-update trial completes normally. Every recorded inner flow, turbulence and transition solve meets its requested target; the native endpoint is finite and passes the limited recorded sign checks. However, all three force-stationarity checks and the nonlinear residual checks FAIL. No coefficient, polar, actual-design ranking or optimization label is released.

The longer history establishes cap80 budget sufficiency for the reported inner tolerance throughout this trial. It does not establish exact linear solutions, nonlinear convergence, a physical cause, or aerodynamic accuracy. Full-history damping is visible, but substantial variation remains in the final window.

## Registered conditions and lineage

Start from the protected **serial 707-update endpoint** in output/e387_lowmach_linear_probe/20261116/cap80/run. The failed four-thread replay is a separate fork and is not used as an initial state. The present endpoint has **1,008 completed lineage updates**:301 original CFL1 updates,401 subsequent unpreconditioned CFL2 updates,5 serial preconditioned cap80 probe updates and this301-update continuation. The100-update low-Mach diagnostic forks and four-thread repeat are excluded. These are bookkeeping counts, not physical time.

Only ITER changes in the effective source case,5 to301. LOW_MACH_PREC=YES, CFL=2 with adaptation disabled, cap80,1e-6 inner target, one thread, mesh, flux, SST-LM, Reynolds/Mach/angle/inflow and reference quantities remain fixed. The executable, mesh, source files and rejected thread-selection evidence are pinned by hashes in experiment.json. The physical benchmark condition remains incompletely qualified.

The five-step serial probe cost13.0624 compute seconds/update, motivating a301-update budget and5,400-second timeout. Actual process wall time including import/output is **2,671.53 seconds (44.53 minutes)**. This is a cost observation for this run, not a hardware benchmark or speedup at fixed accuracy.

The declared stops were iteration/time bounds, solver failure/nonfinite history, or five consecutive complete records missing any inner target. An external monitor polled complete CSV records during this run; the longest miss streak is zero, so no early stop was needed. Standalone campaign execution requires an external caller of monitor() to enforce that five-miss rule; the backend itself enforces iteration/time bounds and solver failure handling.

## Unchanged acceptance assessment

The final300 samples are split into three nonoverlapping100-sample windows; the first sample of this301-sample block is excluded. The force policy requires both successive-mean drift and final-window relative span below0.1%, normalized by the final mean magnitude with a0.001 floor.

| Quantity | Window1 mean | Window2 mean | Window3 mean | Final-window absolute span | Final-window relative span | Result |
|---|---:|---:|---:|---:|---:|---|
| CL | -0.219176 | 0.395102 | 0.386957 | 1.861902 | 481.17% | FAIL |
| CD | 0.502116 | 0.207638 | 0.210276 | 0.153480 | 72.99% | FAIL |
| CMz | 0.262376 | 0.010160 | 0.068259 | 0.571592 | 837.39% | FAIL |

These are diagnostic means of unconverged iterates, not aerodynamic predictions. Failure is not solely due to including the early startup window: the second-to-third mean changes are2.105% for CL,1.254% for CD and85.115% for CMz, and the final-window spans independently fail.

| Nonlinear log10 RMS | Worst sample in final100 | Existing local limit | Result |
|---|---:|---:|---|
| Density | -8.522370 | <=-13 | FAIL |
| Intermittency | -4.823927 | <=-6 | FAIL |
| Transition-Re | -1.557435 | <=-6 | FAIL |

The combined transition check uses the worse of the two equations. These are the project's declared algebraic limits, not universal bounds on physical error. No limits or windows were changed after viewing the outcome. First-ten to last-ten mean log residuals decrease2.21179 for density,0.21286 for intermittency and1.47053 for transition-Re. Reduction and visible damping support continued numerical settling; they do not establish that the requested limits will eventually be reached.

## Inner solves, endpoint and wall scope

All301 flow, turbulence and transition target checks pass, with zero misses in each system. Recorded flow effort ranges **46-61 iterations**, below the cap of80. The checkpoint contains175,775 points with all stored fields finite. Density, energy density, omega and transition Reynolds number are positive; TKE is nonnegative; exported wall pressure and temperature are positive. These are limited checks, not a complete proof of physical admissibility or accuracy. In particular, no global pressure/temperature inference is made solely from positive stored total energy.

Endpoint max y+=0.60314 is from an unconverged state and does not establish wall or mesh accuracy. Initial-to-final wall point-weighted relative L2 changes are100.15% for Cp,22.88% for vector Cf,20.73% for intermittency and12.75% for y+. The initial Cp range is about[-112.33,240.72], versus[-1.242,1.033] at the endpoint: startup evolution is substantial. These are changes between iterates, not measurement errors. Only initial/final wall checkpoints are available here, so this comparison **cannot establish final-window wall stationarity**.

Steady pseudo-iteration oscillations are not evidence of a physical shedding frequency or a reason to declare physical unsteadiness. No new root-cause claim follows from this trial.

## Verification and retained evidence

Two focused tests pass. They cover stop-rule reset/boundary/nonfinite behavior and archived source/input/config/executable/compressed-mesh identities, preserved thread decision, lineage, complete history, original-policy and target-count replay, finite native checkpoint, wall comparison and false release flags. The preceding four-thread replay milestone passed its software checks while failing its numerical execution gate; those are separate outcomes.

The full-history and final100-sample plots were visually inspected. analysis.json retains full window statistics, all target counts, endpoint ranges, sign checks and wall changes. run/ retains the effective case, full CSV, solver log, wall export, compressed mesh, immutable restart input and final native state. Raw duplicate meshes are ignored and reconstruct to the recorded mesh hash. All protected source files remain unchanged. Native CAD and the accepted geometry are untouched.

## Next step

Use the observed damping to budget a further **bounded continuation at unchanged serial cap80 settings**, retaining intermediate native/wall checkpoints so late wall evolution can be tested. Document and verify any output/restart procedure before treating segmented histories as equivalent to a continuous trajectory. Reapply the original three-window policy and monitor all inner targets; do not infer success from extrapolating the current residual slopes.

No new cap/threshold/thread sweep is justified by a cap exhaustion in this trial: none occurred. Numerical settling remains the immediate gate. Mesh/domain sensitivity, inflow/coefficient matching and experimental comparison are separate later gates, followed by actual CAD-section polar coverage, DMS qualification and the3D unsteady-wake route. AC remains deferred; the ten-design final CFD budget is unchanged.
