# Trailing-edge geometry and temporal-scale audit

Completed 2026-11-19 using existing files only. **A short-window alternating component is real, but slow drift dominates the longer history. Several density hotspots lie beside abrupt cell-size transitions. Neither observation establishes a root cause.**

## Temporal method and limits

Five fixed exploratory windows are retained: uninterrupted first10, last10, last50 and last100 updates of the301-update study, and the separate ten-update NONE continuation from the native602 state. History identities and consecutive counters are checked. For each scalar history, fit y=a+b*n+c*(-1)^n by least squares, orthogonalizing the alternating regressor against the intercept and linear trend. Report2*abs(c), the fraction of linear-detrended squared variation explained by the alternating term, and its fraction of total mean-centered variation. These are descriptive diagnostics, not significance tests or new convergence gates. Nonlinear slow drift remains after linear detrending.

| History and window | Alternating peak-to-peak | Share after linear detrending | Share of total variation |
|---|---:|---:|---:|
| Density logRMS, uninterrupted last10 | .000301389 log units | 94.7940% | 13.7664% |
| CD, uninterrupted last10 | .000115530 approximately | 99.8809% | 54.0591% |
| CL, uninterrupted last10 | .00036170 approximately | 99.3565% | .4205% |
| Density logRMS, uninterrupted last100 | .000234911 log units | .3070% | .3066% |
| CD, uninterrupted last100 | .000109863 | 1.7733% | .1723% |
| CL, uninterrupted last100 | .000362176 | .0503% | .0435% |

The short-window percentages after detrending must not be described as percentages of all solution drift. The near-alternating ten-update remainder coexists with a much larger slow trajectory over100 updates. Smoothing away the zigzag would therefore not establish convergence. Its presence in the uninterrupted last10 proves the restart did not originate this observed temporal component. The next restarted10 also retains it: alternating peak-to-peak .00030294 density log units and .00011598 in CD. This does not prove exact uninterrupted/restarted trajectory equivalence.

These are steady pseudo-iteration histories, not physical-time samples. No physical oscillation frequency, vortex-shedding period or rotor torque ripple follows. Only one spatial residual map is available, so temporal oscillation at the mapped maximum-density node has not been demonstrated directly.

## Geometry at the ten largest density-residual nodes

Primal polygon edges define neighbors, excluding quadrilateral diagonals. For every hotspot, record incident winding-normalized corner metrics, edge lengths, cell areas and area ratios across cells sharing an edge. Directional coverage is described by G=sum(u_j*u_j^T), where u_j is the unit vector from the node to each neighbor. This geometry-only Gram matrix is not the runtime SU2 gradient operator, a discretization error estimate or a mesh-independence test.

The maximum-residual node98716 at(1.002040,.005397794) has four neighbors and four incident cells: corner metric .98349, longest/shortest cell-edge ratio3.90119, edge lengths .000411448-.001601847 chord, adjacent-cell area ratio1.21261 and directional Gram condition1.06771. No degenerate directional coverage or inverted-cell indication is found at that node.

However, nearby top-ten nodes have much larger cell-area changes across shared edges:

| Mesh node | x/chord | y/chord | Maximum edge-adjacent cell-area ratio |
|---|---:|---:|---:|
| 98675 | 1.000508 | .00586665 | 11.5113 |
| 98674 | 1.000461 | .00545792 | 10.4404 |
| 98673 | 1.000418 | .00508635 | 9.4673 |
| 98676 | 1.000560 | .00631625 | 11.5113 |

Across the ten nodes, maximum incident-cell area spread is16.0397; maximum directional Gram condition is1.85399. Some incident corner metrics fall to .20210, remaining positive. Positive corner quality alone therefore missed a relevant size-transition feature. This is a plausible place to examine reconstruction sensitivity; there is no demonstrated causal relation, mesh independence or rotor-CAD defect.

## Next bounded discriminator

Before rebuilding the mesh, test whether the current pseudo-time step sustains the short alternating component. Compare fixed CFL20 against the existing CFL200 control from the identical native602 state, with the current unlimited scalar setting and identical spatial discretization. Ten updates per branch, common linear cap200/tolerance1e-6 and unchanged physics/mesh preserve a focused comparison. Previous CFL20/200 experiments started at native301, so they do not answer the same developed-state question.

Preregister amplitude and residual safeguards before the solve. A smaller step can trivially reduce per-update movement; even a positive damping result would not prove faster convergence, resolve slow drift, demonstrate a mesh cause or qualify aerodynamic output. Do not automatically extend it into a long convergence run. Local mesh gradation remains a separate hypothesis requiring a carefully controlled remesh and validation if pursued.

## Verification

Three tests pass: recovery of a known trend-plus-alternation signal and constant-case handling; regular-grid stencil geometry and directional coverage; and pinned archive inputs/no-physical-release scope. All source hashes remain unchanged. temporal_scales.png was inspected and shows the different100-update and10-update scales clearly. No CFD, CAD modification, physical labels or production setting was released.

```powershell
python -m aero.e387_trailing_edge_audit output/e387_trailing_edge_audit/new_audit
python -m unittest discover -s tests -p 'test_e387_trailing_edge_audit.py' -v
python -m tools.plot_e387_trailing_edge_audit output/e387_trailing_edge_audit/20261119/end602
```
