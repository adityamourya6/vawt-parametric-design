# Resolved-inner-solve continuation: nonlinear acceptance fails

## Controlled block

The existing fixed-CFL-25.393 / cap-20 pilot was continued for 301 updates with no physical or numerical option change other than the update count. The source state is preserved by hash. The combined fixed-step series has 402 samples, with the restart boundary at local series index 101; it follows the original 5,004-update archived checkpoint. Full histories and every coupled linear-solver statistic are retained.

## Acceptance result

| Check | Measured result | Existing screen |
|---|---:|---:|
| CL maximum successive window-mean drift | 0.07052% | <0.1% |
| CD maximum successive window-mean drift | 0.39573% | <0.1% |
| CMz maximum successive window-mean drift | 0.08924% | <0.1% |
| Worst final-window density log RMS | -11.20712 | <=-13 |
| Worst final-window transition log RMS | -3.58525 | <=-6 |
| Flow inner linear target misses | 0/301 | 1e-6 target |
| Turbulence inner linear target misses | 0/301 | 1e-6 target |
| Transition inner linear target misses | 0/301 | 1e-6 target |

The final-window force spans are also assessed in assessment.json. Lift and moment pass both span and mean-drift checks; drag fails. Transition Reynolds residual initially decreases, then rebounds rather than approaching -6. Maximum flow linear iterations are 12, below cap 20. Thus the unresolved outer solution cannot be attributed simply to this cap truncating the inner solves during the tested block.

Relative L2 changes between the source and final restart fields are about 3.33e-6 for density, 0.04331 for intermittency, and 0.05062 for transition Reynolds state. These describe state evolution over 301 updates, not error against an exact solution. Their size reinforces that the transition solution is still changing despite seemingly small force slopes.

## Decision and next work

The proposed numerical repair is not accepted as a converged polar generator. Preserve the measured failure; do not extend this setting indefinitely or relax the thresholds to release coefficients. Root cause of the nonlinear stall remains unresolved. A further experiment must target an explicit remaining hypothesis such as spatial-gradient/transition transport discretization, mesh effects or steady-solution applicability, with a matched control and suitable averaging/convergence evidence. The current steady history alone does not establish physical unsteadiness.

Experimental matching preparation may proceed independently, but benchmark validation, actual-section polar release, actual-CAD aerodynamic ranking and optimization remain gated. Numerical thresholds still require a documented error/uncertainty rationale before any future polar release. No measurement agreement or physical accuracy follows from passing the software checks.

## Verification

The 402-sample chart was inspected. The focused SU2 tests replay the unchanged screen, source/run fingerprints, single update-count change and exact joined-history offsets. Original CAD and reference states were not changed; qualified coefficients remain null.
