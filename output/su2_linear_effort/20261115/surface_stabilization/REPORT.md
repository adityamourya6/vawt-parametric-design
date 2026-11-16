# E387 wall and regional stabilization

## Controlled experiment

Does the near-airfoil solution stabilize while downstream residuals decay? A 300-update interval retains the preceding WLS checkpoint's mesh, physics, CFL 25.393, linear cap 20, pinned executable and single thread. Only iteration cap/output selection change. Each independent probe advances one update: observations at lineage updates 5,508 and 5,808 are separated by 300; main interval ends at 5,807. Initial probe forces/residuals equal the first main record. Source checkpoints remain immutable.

## Results

The unchanged three-window numerical screen **fails**. All inner flow, turbulence and transition solves reach their logged -6 target.

| Diagnostic | Result |
|---|---:|
| Lift maximum successive 100-update mean change | 0.0831%, passes |
| Drag maximum successive mean change | 0.4015%, fails 0.1% criterion |
| Moment maximum successive mean change | 0.1338%, fails |
| Worst final-window density log10 RMS | -11.1703, required <= -13 |
| Worst final-window transition log10 RMS | -3.64884, required <= -6 |
| Near-airfoil transition-Reynolds residual RMS final/initial | 0.6574 |
| Downstream transition-Reynolds residual RMS final/initial | 0.8830 |
| Near-airfoil intermittency/transition-Reynolds state L2 change | 3.362% / 3.256% |
| Wall pressure-coefficient relative L2 change | 0.3332% |
| Wall skin-friction vector relative L2 change | 0.9208% |
| Wall intermittency/effective-intermittency relative L2 change | 19.193% |
| Maximum endpoint wall y+ | 0.3223 |

Regions use fixed point sets and unweighted norms; wall comparison uses the same 824 points. Relative L2 is norm(final-initial)/norm(initial), a change metric rather than error against an exact solution. The plot shows Cf vector magnitude; the metric compares components. No arbitrary intermittency threshold is used to infer transition location.

## Decision

Residual decay continues, but the near-airfoil and wall transition fields remain evolving. This does not support treating the remaining problem as downstream-only. Small y+ and similar pressure curves do not establish convergence, mesh adequacy or physical accuracy. No qualified polar or actual-CAD performance labels are released.

Avoid repeating cap/gradient experiments without a new hypothesis. Next recover and match the benchmark contour/chord, coefficient conventions and inflow/transition assumptions. Assess numerical/mesh/domain behavior separately from measurement agreement, then establish actual-section Reynolds/angle coverage and separated-flow credibility. Do not tune controls merely to reproduce measured coefficients.

The approved sequence remains credible actual-section polars -> qualified DMS mean power -> demonstrated 3D unsteady wake/torque histories -> selected CFD. AC is deferred. DMS strip-model insensitivity cannot justify discarding helical inputs or supplying validated dynamic ripple.

## Verification

35 SU2-focused tests pass: analytic wall changes and coordinate guards, unchanged physics/numerics, source identities, probe/main alignment, assessment replay and surface/compressed-volume hashes. Both figures were visually inspected. Raw volume VTK is reproducible from tracked gzip and ignored; surface VTK, manifests, restart inputs/outputs, mesh, histories and logs are retained. These checks validate the investigation/provenance, not aerodynamic accuracy.
