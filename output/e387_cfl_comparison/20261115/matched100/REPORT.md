# Measured E387: matched-start fixed-CFL comparison

## Decision

**Reducing fixed CFL from 1 to 0.25 does not demonstrate a convergence repair.** Both density and transition-Reynolds residuals grow across these short continuations. At equal nominal sum(CFL), the force histories are very close, supporting slower advancement as a major explanation for the smaller changes after 100 low-CFL updates. Residual differences remain; this is not a proof of identical trajectories or an established cause of the numerical problem.

No CFL setting is promoted as an accepted repair. No coefficients are qualified for polars, actual-CAD evaluation or optimization.

## Controlled experiment

Two sequential, one-thread 100-update forks start from the exact same immutable 301-update checkpoint. Mesh, executable, physical/reference inputs, model, gradients, fluxes and linear cap remain fixed. The paired final configurations differ **only in CFL_NUMBER**. Adaptive CFL is disabled. Both copied restart inputs match the source SHA; the source endpoint, configuration and wall export are unchanged.

The first CFL=1 history record exactly replays the saved one-update restart-load probe for all checked forces/residuals. The lower-CFL initial minimum/maximum local steps are one quarter of control within printed precision, confirming a real step-size change rather than a label change.

Each fork reaches lineage update-count 401 from the common 301-update endpoint. They are separate trajectories; they are not concatenated into 501 physical or main-trajectory updates. Their 200 new updates are investigation work on one reference section, not rotor-design evaluations.

## Equal-update observations

The following are last-ten minus first-ten means of logged log10 RMS values. A positive change indicates higher residual magnitude; these ten-update summaries do not replace the existing convergence policy.

| Diagnostic | CFL=1, 100 updates | CFL=0.25, 100 updates |
|---|---:|---:|
| Density mean log10 RMS change | +0.23228 | +0.13810 |
| Transition-Re mean log10 RMS change | +0.22270 | +0.12354 |
| Inner flow/turbulence/transition target misses | 0 / 0 / 0 | 0 / 0 / 0 |
| Endpoint maximum y+ | 0.88565 | 0.84614 |
| Observed process time including import/output | 83.72 s | 73.75 s |

All histories and final native restart fields are finite. That does not establish numerical stability over longer runs or physical admissibility/accuracy. Instantaneous y+ below one does not qualify an unconverged wall solution. Process times are single observations, not runtime guarantees.

Each branch has only 100 samples. The unchanged three nonoverlapping 100-update convergence screen therefore returns insufficient branch history; no shorter acceptance window is substituted. Reported residual levels are also far from the existing targets. The original fresh-block failed screen remains preserved separately.

## Auxiliary progress comparison

The control's first 25 updates and all 100 lower-CFL updates have nominal sum(CFL)=25. This is **not physical time**, nor does it exactly match spatially varying local steps or nonlinear states. It is an auxiliary diagnostic to avoid treating reduced advancement per update as automatic improvement.

At that budget, lower-CFL versus control endpoint force differences are approximately:

- CL: 0.00216% relative difference.
- CD: 0.00400% relative difference.
- CMz: 0.000574% relative difference.

These quantify mutual agreement of two unqualified calculations, not error against experiment. The lower-CFL density residual is 0.02109 log10 units higher and transition-Re residual 0.03832 units lower at these endpoints. There is no across-the-board residual improvement. Full curves and exact endpoint values are retained; no matched-budget checkpoint-field comparison is claimed because the control's 25-update state was not separately exported.

## Verification and next step

54 focused SU2/E387 tests pass: analytic diagnostic trends and invalid-sequence guards, paired-option isolation, actual CFL/local-step ratios, mesh/restart identities, complete history replay, finite endpoint layouts, saved-probe replay, nominal-budget indexing and retained false eligibility flags. The updated full-history and nominal-budget figure was inspected. Compressed native meshes, immutable inputs, endpoint checkpoints, wall exports, logs and timings are retained.

Next localize growing algebraic residuals on this **new hybrid mesh**, relate them to wall-pressure/transition fields, local mesh metrics and flow regions, and inspect incident turbulence before selecting another repair hypothesis. The old all-quad tutorial's downstream-hotspot result cannot be transferred automatically to this different geometry and mesh. Repeating CFL/cap sweeps or simply lowering CFL is not justified as a demonstrated cure by this experiment. Physical benchmark, actual-section polars, DMS and unsteady-wake qualification remain outstanding; AC is deferred.
