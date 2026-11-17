# Shared scalar-step test: residual change, negligible force response

## Outcome

Two matched 100-update branches are now complete from the same saved 1,309-update state. Factor 2 lowers several SST/LM residual measures, but the force histories are nearly identical. Wall fields continue to evolve in both branches. **No scalar setting, aerodynamic coefficient, polar or rotor-design label is promoted.**

This is a solver-convergence experiment on one fixed E387 reference section, not a change to the rotor design parameterization. Each branch ends at lineage count 1,409; the forks are not summed into a single trajectory.

## Source-backed intervention and execution recovery

The pinned source trace in output/e387_scalar_step_audit/20261116 shows that CFL_REDUCTION_TURB controls both SST and LM local scalar steps through the inherited scalar solver. With fixed flow CFL, the shown within-branch relation is dt_scalar=r*dt_flow. Only this shared factor differs between the branches, r=1 versus r=2. Flow CFL 2, adaptation disabled, LOW_MACH_PREC=YES, cap 80, the 1e-6 inner target, one thread, geometry, mesh, executable, physical inputs and reference quantities remain fixed.

The original control timed out after 88 finite records under its requested 900-second execution budget. That failure remains in ../matched100. The candidate completed 100 updates. The recovery reruns only the timed-out control with a 3,600-second operational budget; case bytes and copied initial-state bytes are identical, and **all 88 earlier numeric records reproduce exactly**. This verifies the reported prefix, not an unavailable saved internal state at update 88.

The completed candidate is reused unchanged, with input, metadata, history, native/wall output and force-file hashes verified. It is not rerun to seek a better outcome. The replacement control partly overlaps the original candidate, with each process remaining single-threaded. Budgets and host scheduling differ, so there is no elapsed-time efficiency ranking. The 100-update numerical target and all qualification gates remain unchanged. experiment.json, r1_replay.json and candidate_provenance.json retain this provenance.

The source-implied scalar-step ratio is not a directly exported runtime scalar dt. Local flow dt evolves with the solution, and this comparison is not equal physical time. Both SST and LM change together; it does not isolate an LM-only effect or establish a cause of the original slow settling.

## Numerical observations

Values below are final-ten means of log10 algebraic RMS, compared within each equation. They are not physical-error estimates or a weighted accuracy score.

| Equation | Factor 1 | Factor 2 | Factor 2 minus factor 1 |
|---|---:|---:|---:|
| Density | -9.041730 | -9.041729 | +0.00000047 |
| SST k | -13.619534 | -13.640461 | -0.020927 |
| SST omega | -4.329782 | -4.414737 | -0.084955 |
| Intermittency | -5.269535 | -5.305674 | -0.036139 |
| Transition-Re | -1.895646 | -2.133750 | -0.238104 |

All 100 recorded flow, turbulence and transition inner targets pass in both branches. Both native endpoints contain 175,775 finite points, pass the limited recorded sign checks, and match their final numbered copies. Endpoint max y+ is 0.54391 in both cases; it does not establish wall/mesh accuracy or convergence.

The original steady screen still requires three nonoverlapping 100-sample windows. These short branches cannot qualify it. Density and transition residual levels remain far from its limits, and the force curves continue to drift. No window, tolerance or physical gate is relaxed.

## Force and wall response

Maximum absolute differences across the 100 matched force records are:

| Quantity | Maximum factor-2 versus factor-1 difference |
|---|---:|
| CL | 3.20e-8 |
| CD | 1.13e-8 |
| CMz | 1.712e-8 |

The [comparison figure](comparison.png) shows the overlapping force curves alongside the separate SST/LM residual traces. The response applies to this state and finite interval; it does not establish insensitivity at other states, shapes or operating conditions.

Candidate-versus-control wall relative L2 differences are about 2.456e-5% for Cp, 8.474e-7% for vector Cf, and **4.046% for intermittency**. The scalar solution has changed, while the recorded force/shear response is negligible over this interval. This does not justify removing a physical model or claiming physical accuracy.

Relative to the common source, both branches still change wall Cp by about 2.445% and vector Cf by 4.824%. Intermittency changes 4.250% with factor 1 and 8.128% with factor 2. These are point-weighted numerical state changes, not measurement errors or newly fitted release thresholds.

The printed aggregate endpoint force decomposition is identical to six decimal places:

| Coefficient | Total | Pressure | Friction | Momentum |
|---|---:|---:|---:|---:|
| CL | 0.414318 | 0.419900 | -0.005582 | 0 |
| CD | 0.162695 | 0.014740 | 0.147955 | 0 |
| CMz | 0.069632 | 0.076751 | -0.007119 | 0 |

The parser checks component sums and agreement with the final history at the printed precision. Friction supplies about 91% of the current reported drag. This is an unconverged decomposition, not a validated drag prediction or an experimental-error estimate. Its dominance and continuing wall-friction change motivate the next investigation; they do not identify a cause by themselves.

## Verification and next step

Five focused tests pass across the original and recovered records. They verify matched case/input/mesh/executable/audit identities, single-factor isolation, preserved failures, exact timeout-prefix recovery, unchanged cached candidate outputs, all residual/force diagnostics, original insufficient-history flags, finite numbered endpoints, wall comparisons, force-component sums and false physical-release flags. The comparison figure was inspected. All raw attempts and complete recovered states are retained; native CAD and the accepted geometry are untouched. Raw audit/output bytes referenced by hashes are preserved through Git attributes.

**Next audit near-wall velocity, no-slip/shear and viscosity/reference scaling, then the flow pseudo-time step and linear conditioning at the saved factor-1 control endpoint.** Use those checks to choose a bounded warm-start flow-convergence experiment before another long run. Do not attribute the problem to scalar stepping alone, raise an already nonbinding inner cap without evidence, or tune inflow/geometry to match a target force. Factor 2 remains an experimental solver setting; factor 1 remains the comparison control.

Numerical settling is still incomplete. Mesh/domain sensitivity, benchmark condition/coefficient matching and experimental comparison remain separate later gates, followed by actual CAD-section polar coverage, DMS qualification and the 3D unsteady-wake route. AC remains deferred and the ten-design final CFD budget is unchanged.
