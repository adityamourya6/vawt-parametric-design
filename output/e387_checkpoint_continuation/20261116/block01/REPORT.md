# Checkpointed continuation: late wall evolution remains material

## Outcome

The continuous301-update serial trial completes in **1,626.05 seconds (27.10 minutes)**. Every recorded inner flow/turbulence/transition target passes. All three retained native states are finite and pass the limited recorded state/wall sign checks. However, the original force/residual history screen FAILS, and direct checkpoint comparisons show continuing late wall-field evolution. No aerodynamic coefficient, polar, rotor ranking or optimization label is released.

This resolves the previous observation gap: the wall changes below are measured over actual later100-update intervals, rather than inferred from a startup-to-endpoint comparison. They are numerical state changes, not errors against experiment or physical-time fluctuations.

## Controlled procedure and checkpoints

Start from the preserved1,008-update serial cap80 endpoint. The present endpoint has **1,309 completed lineage updates**. The short output/guard verification runs are separate forks and are excluded. One initial restart loads the source; there are **no additional restarts within this301-update trial**. Bitwise continuity with the preceding separate long run is not assumed.

Physical inputs, geometry, mesh, pinned executable, Roe flux, SST-LM, LOW_MACH_PREC=YES, fixed CFL2, cap80,1e-6 inner target and one thread remain unchanged. Only OUTPUT_WRT_FREQ changes500 to100 and the two numbered-copy output flags are enabled. These output semantics were first checked against pinned source and an exact matched three-update replay. The guarded execution path was checked by37 backend/SU2 tests and a separate exact three-update replay.

The1e-6 target, original three100-window acceptance policy,301-update bound and5,400-second timeout were declared before launch. The runner automatically polls complete history and stops its owned child on five consecutive inner-target misses or invalid/nonfinite complete history, preserving explicit failure metadata. No guard stop or timeout occurs here.

| Local zero-based counter | Completed branch updates | Completed lineage updates | Native/wall result | Max y+ |
|---:|---:|---:|---|---:|
| 100 | 101 | 1,109 | finite; recorded signs pass | 0.58163 |
| 200 | 201 | 1,209 | finite; recorded signs pass | 0.56615 |
| 300 | 301 | 1,309 | finite; recorded signs pass | 0.55467 |

The final base files match the final numbered copies by hash. Counter mapping matters: the201-to301 wall interval spans exactly the updates in the final100-sample history window. Native files retain175,775 points; wall comparisons use the same2,354 points. Positive density/energy/omega/transition-Re, nonnegative TKE and positive wall pressure/temperature are limited endpoint checks, not a complete physical-admissibility or mesh-accuracy proof. Max y+ below1 in an unconverged state is not independent wall/mesh validation.

## Original history screen

The first sample of this301-sample branch is excluded; the remaining300 form three nonoverlapping100-sample windows. Both maximum successive-mean drift and final-window span must be below0.1%, normalized by the final mean magnitude with the existing0.001 floor.

| Quantity | Window1 mean | Window2 mean | Window3 mean | Max relative mean drift | Final relative span | Result |
|---|---:|---:|---:|---:|---:|---|
| CL | 0.374221 | 0.382953 | 0.395594 | 3.195% | 5.523% | FAIL |
| CD | 0.194784 | 0.183593 | 0.174338 | 6.419% | 4.678% | FAIL |
| CMz | 0.061806 | 0.062867 | 0.065518 | 4.047% | 7.670% | FAIL |

These are diagnostic unconverged means, not qualified aerodynamic predictions. Final-window absolute spans are0.021850 in CL,0.008155 in CD and0.005026 in CMz. A visually quiet curve does not establish the declared stationarity tolerance.

| Nonlinear log10 RMS | Worst sample in final100 | Existing local limit | Result |
|---|---:|---:|---|
| Density | -9.038302 | <=-13 | FAIL |
| Intermittency | -5.170215 | <=-6 | FAIL |
| Transition-Re | -1.840132 | <=-6 | FAIL |

These are the project's declared algebraic limits, not universal physical-error bounds. Density reduction is nearly flat over this branch, while intermittency decreases slowly. No threshold or window was relaxed. All301 recorded inner target checks pass in each of the three systems; flow requires32-50 iterations. Reported inner convergence does not establish exact linear solutions or nonlinear/physical accuracy.

## Direct late wall observations

Values are point-weighted relative L2 changes between saved wall fields; Cf includes its vector components. No new release threshold is fitted to these observations.

| Wall field | Updates101 to201 | Updates201 to301, final100 |
|---|---:|---:|
| Pressure coefficient | 9.372% | 3.243% |
| Skin-friction coefficient | 5.688% | 5.219% |
| Intermittency | 5.049% | 4.608% |
| y+ | 2.889% | 2.647% |

Pressure-field change decreases, but friction and intermittency still change by several percent over the final interval. These observations establish continuing numerical wall evolution. They do not identify its cause, demonstrate physical unsteadiness, localize the current global residual, or quantify error against measurements. Historical residual hotspot maps cannot be assumed to describe this later state.

## Verification, evidence and next decision

Four focused checkpoint tests pass: two for the I/O policy and two for this continuation. They check source/input/executable/mesh/proof hashes, output-only option isolation, all301 history records and original-policy/target-count replay, all numbered native states, exact counter/lineage mapping, both100-update wall comparisons, final/base equality and false physical-release flags. The full and final100-sample figures were inspected. All protected source files remain unchanged; native CAD and accepted geometry are untouched.

analysis.json contains complete statistics and wall comparisons. run/ retains effective configuration, full history/log, immutable restart input, final base output, all three numbered native/wall checkpoint pairs and the compressed mesh. experiment.json records the preregistered procedure and proof identities. Raw duplicate meshes are ignored and reconstruct to the recorded input hash. One fixed reference section was evaluated; this adds no qualified rotor-design dataset rows.

**Next investigate slow coupled flow/transition settling with the retained later states and pinned scalar time-step source, before another long extension.** The existing v8.6.0 scalar-step audit in output/su2_linear_effort/20261115/fixed_step_cap20/scalar_timestep_source.json provides a starting point; trace its applicability to the current preconditioned setup before selecting a bounded matched-start sensitivity test. No new time-step setting or root cause is established by this report. Inner-cap exhaustion is absent here, so another cap increase has no supporting evidence from this trial.

Retain the current branch/checkpoint as the control, preserve the existing acceptance policy and monitor all inner targets in any follow-up. Numerical settling remains the immediate gate. Mesh/domain sensitivity, benchmark inflow/coefficient matching and experimental comparison remain separate gates, followed by actual CAD-section polar coverage, DMS qualification and the3D unsteady-wake route. AC remains deferred and the ten-design final CFD budget is unchanged.
