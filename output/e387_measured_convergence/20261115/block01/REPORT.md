# Measured E387: first bounded convergence block

## Outcome

The 301-update fresh block completes successfully and retains a finite native restart state. **It fails the unchanged numerical convergence screen.** No polar coefficients or actual-design performance labels are released.

The initial force/residual record exactly matches the prior pinned import run for every checked quantity. Mesh, executable, one thread, fixed CFL=1, linear cap=20, nominal Re/Mach/incidence/reference quantities and inflow assumptions remain unchanged. Relative to the import configuration, only ITER and OUTPUT_FILES differ. This is a fresh run because the import-only run had no restart output.

## Numerical assessment

| Quantity | Observed | Existing criterion |
|---|---:|---:|
| Lift maximum successive 100-update mean change | 0.4716% | <0.1% |
| Drag maximum successive mean change | 31.5852% | <0.1% |
| Moment maximum successive mean change | 1.3076% | <0.1% |
| Worst density log10 RMS, final 100 updates | -5.90009 | <=-13 |
| Worst transition log10 RMS, final 100 updates | -0.429325 | <=-6 |
| Inner flow / turbulence / transition target misses | 0 / 0 / 0 | Logged target -6 |

All force stationarity checks also include final-window relative span; all fail. The residual/force history is retained in full, including startup. The transition-Reynolds residual grows late in the block, while drag continues to change. Successful inner solves do not establish nonlinear convergence, and increasing the linear cap is not justified by target misses in this block.

The observed pressure and skin-friction fields remain strongly affected by startup. Apparent flattening of a force curve does not override the numerical screen or establish physical behavior. The recorded diagnostic coefficients must not be compared as converged values against NASA data or inserted into a polar family.

## Wall observations

The endpoint has 2,354 wall points, maximum y+=0.7877112 and no exported wall points above y+=1. The initial import maximum was 1.413708. Endpoint intermittency ranges from 0.171669 to 0.949853. Passing an instantaneous y+ target does not establish converged wall resolution, transition accuracy or mesh independence.

The wall figure compares the same points at startup update 1 and endpoint update 301. Its relative L2 changes quantify startup-to-endpoint evolution; they are not successive settled-window stability statistics. No arbitrary intermittency threshold is used to declare a physical transition location.

## Checkpoint and restart readiness

The saved checkpoint has 175,775 points and the expected ten 2D SST-LM fields, all finite. Binary-format/field identity and SHA checks pass. An isolated one-update probe then loads this exact checkpoint in the pinned executable and completes a finite next history record. Its copied input matches the source byte-for-byte, and the source endpoint is unchanged.

The main block remains **301 updates**. The isolated probe reaches update-count 302 on a separate branch of the trajectory and is not appended to the main screen. This checks restart loading, not bitwise equivalence to an uninterrupted longer trajectory or preservation of adaptive pseudo-time state. All aerodynamic eligibility flags remain false.

## Verification and interpretation

52 focused SU2/E387 checks pass, including synthetic restart layout/truncation/nonfinite/field-name guards, archived control and history replay, source/input/output identities, exact fresh-start alignment and isolated restart preservation. The full history and wall-evolution figures were inspected. Native restart, histories, settings, tool identities, wall export and compressed mesh evidence are retained; raw reproducible mesh copies are ignored.

This completes the bounded-block investigation and restart-readiness step, not the aerodynamic benchmark. The inherited nominal Tu=0.06% and viscosity ratio=1 remain unqualified incident-turbulence assumptions. Mesh/domain/geometry sensitivity, moment conventions and experimental uncertainty are separate remaining gates.

## Next step

Use the preserved endpoint for a controlled numerical-stability investigation before an uncontrolled long extension: keep geometry, physical inputs and the acceptance screen fixed; compare a short unchanged-setting continuation against one explicitly registered pseudo-time/CFL hypothesis. Track complete force/residual/linear histories and wall pressure/transition changes. A lower or higher CFL may change settling speed without curing a problem, so do not equate residual reduction per update with physical validation. The growing late transition residual requires diagnosis; no startup cause or repair has been established by this block.

Only after numerical convergence should mesh/domain/inflow/geometry sensitivity and measurement agreement qualify the section solver. Actual-CAD polars, DMS optimization and unsteady-wake/ripple work remain downstream; AC is deferred.
