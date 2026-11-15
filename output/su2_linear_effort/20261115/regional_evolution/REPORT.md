# Regional evolution over a controlled 100-update interval

## Matched observations

The saved WLS checkpoint was advanced for 100 updates with unchanged physical inputs, gradient method, mesh, fixed CFL 25.393, cap 20 and one thread. The initial and endpoint export probes each add one update, so their observations are separated by exactly 100 updates. The initial probe's force/residual history matches the first interval update. Baseline source and compressed-export identities are verified; the baseline manifest fingerprint was added during execution and checked byte-for-byte against committed baseline 2ee1f83. The original accepted artifacts were not changed.

## Result

| Regional observation | Initial | Final | Change |
|---|---:|---:|---:|
| Near-airfoil transition-Reynolds residual RMS | 3.7534e-5 | 3.1078e-5 | -17.2% |
| Downstream transition-Reynolds residual RMS | 9.0329e-4 | 4.8193e-4 | -46.6% |
| Full-domain transition-Reynolds residual RMS | 3.4062e-4 | 1.8275e-4 | -46.3% |
| Transition squared-residual centroid X | 8.043 | 18.930 | +10.887 mesh units |
| Intermittency squared-residual centroid X | 21.025 | 26.339 | +5.314 mesh units |

The maximum transition-Reynolds residual point changes from X about 4.96 to X about 46.32, while its amplitude falls from 0.09356 to 0.01562. A maximum can switch between points; this is not tracking a material parcel or measuring a physical convection velocity. The complete distribution and centroid shifts support a changing downstream concentration rather than a fixed dominant defective cell.

Near-airfoil state L2 changes are approximately 1.537% for intermittency and 1.583% for transition Reynolds number; downstream changes are about 0.233% and 0.187%, respectively. These are relative changes between rounded exported states, not errors against an exact flow. The near region contains 85,414 points; the downstream region contains 20,805. Regions are the same fixed coordinate boxes as the preceding localization audit and do not tile the entire domain.

CL, CD and CMz change by approximately -0.0478%, -0.2539% and -0.0227% between the probe endpoints. These endpoint changes are not the same statistic as successive 100-update window-mean changes in the existing convergence screen. This 100-update interval alone cannot pass the three-window screen.

## Interpretation and decision

The downstream transition residual is evolving, moving and decaying over the tested interval. That is useful evidence for a transport-adjustment hypothesis; two snapshots cannot establish its final cause, a relaxation rate, or physical unsteadiness. The near-airfoil state continues evolving and drag is still changing materially. Do not declare convergence from the reduced global residual or silently substitute regional norms for the old release gate.

The next numerical assessment should retain regional/state observations over a sufficiently long window to observe whether the downstream concentration exits or persists, while independently checking force, pressure/skin-friction and transition-location stability near the airfoil. A mesh/domain sensitivity or time-accurate calculation remains a separate investigation if steady stabilization is not established. Actual-section polar release and CAD optimization remain gated.

## Verification

Thirty-three focused SU2 tests pass, including analytic regional norms/centroids, matched initial-probe alignment, source hashes and lossless volume export checks. Both regional comparisons were replayed and the plot inspected. No physical accuracy, mesh independence or qualified coefficient release is claimed.
