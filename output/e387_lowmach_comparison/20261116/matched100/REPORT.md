# Matched low-Mach preconditioning test: no setting promoted

Both100-update branches complete from the same preserved702-update checkpoint. Only LOW_MACH_PREC differs (explicit NO/YES). Mesh, pinned executable, physical/reference inputs, CFL2, one thread,20-iteration cap and1e-6 inner target are identical. This is a numerical-conditioning test, not physical time or experimental validation. The source-supported hypothesis and100-update bound were recorded before launch.

## Observed result

| Observation | Off, control | On, candidate |
|---|---:|---:|
| Flow inner target misses | 0/100 | 100/100 |
| Recorded flow iterations per update | 5 | 20, at cap |
| Flow linear log10 relative residual range | -7.43733 to -7.19737 | -3.30464 to -2.02794 |
| Final-ten mean density log10 RMS | -6.66827 | -7.66741 |
| Final-ten mean intermittency log10 RMS | -4.74075 | -4.73557 |
| Final-ten mean transition-Re log10 RMS | -1.20966 | -0.87226 |
| CL range over100 samples | -1.76612 to1.98670 | -18.25784 to22.24229 |
| CD range over100 samples | 0.87490 to2.06359 | -10.64672 to17.51105 |

Both branches meet every recorded turbulence/transition inner target, retain finite native endpoints, and pass the limited recorded endpoint sign checks. Endpoint max y+ is0.62384/0.65440; these unqualified states do not demonstrate mesh independence or physical accuracy. Source files and audit remain unchanged. Each branch is a separate fork with802 completed lineage updates, not a combined902-update trajectory.

The lower candidate density residual alone is insufficient. Force excursions remain large, transition residuals remain far above the existing limit, and the candidate's flow system is under-solved at every recorded update. The result does not isolate an accurately solved nonlinear preconditioner effect: switching the matrix also makes the fixed inner-solve budget insufficient. It establishes that this combined configuration is not acceptable, not that low-Mach preconditioning is inherently invalid or that initialization/physical unsteadiness is the cause.

Neither100-update history is long enough for the original three100-window steady screen. No window/threshold is shortened and no favorable force endpoint is used as an optimization label. Wall Cp relative L2 changes from the common start are134.94%/225.63%; vector Cf changes10.20%/9.78%. These are evolving numerical states, not measurement errors.

## Verification and next action

Two focused tests pass: source/audit/case/restart/mesh/executable identities, matched option isolation, fixed CFL in every row, full history and original-screen replay, endpoint/checkpoint and wall replay, and false promotion flags. The six-panel comparison figure was visually inspected; both full histories, logs, initial/final states, effective cases, wall exports, compressed meshes and timings are retained. Software checks do not qualify aerodynamic accuracy.

Next perform a short five-update budget probe from the same702-update start, retaining preconditioning ON and all other settings while increasing only the flow linear cap from20 to80. ITER changes from100 to5 solely to bound this probe; compare its five records with the first five existing cap20 records. The larger cap is a computational bound, not a guarantee of meeting tolerance. Its purpose is to determine whether target recovery is possible before another long trial. Do not relax the1e-6 target, infer convergence from five updates, or promote a coefficient. A longer comparison is justified only after reviewing the actual target/finite-state evidence.

Actual CAD polars, DMS qualification and3D wake/torque validation remain downstream; AC stays deferred. qualified_coefficients=null and every physical/actual-design eligibility flag remains false.
