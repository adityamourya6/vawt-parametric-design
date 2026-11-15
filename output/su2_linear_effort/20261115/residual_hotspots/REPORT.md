# Residual localization and mesh corner-quality audit

## Probe and verification

One additional steady update was executed in a separate output folder from the saved WLS checkpoint. Only the iteration count and export settings change. The source checkpoint remains byte-identical. The complete solver output is retained as lossless flow.vtk.gz, with hashes of both compressed and original bytes; the ignored raw flow.vtk is reconstructed for analysis.

The exported pointwise residuals were checked rather than assumed to have the same normalization as history RMS. For density, intermittency and transition Reynolds number, log10(sqrt(mean(exported_residual^2))) matches the one-update history to less than 5e-9 log units, consistent with ASCII rounding. The contribution fractions below therefore describe the squared history-RMS numerator for this particular probe, not a physical error norm or volume-weighted integral.

## Residual concentration

| Equation | Squared-residual share in top floor(1% of points) | Share downstream of X=1.2 | Share in near-airfoil box |
|---|---:|---:|---:|
| Density | 55.92% | 63.34% | 15.77% |
| Intermittency | 99.63% | 99.60% | 0.395% |
| Transition Reynolds number | 99.07% | 99.20% | 0.703% |

The near-airfoil box is -0.2 < X < 1.2, -0.25 < Y < 0.25 in the original mesh coordinate system. The downstream corridor X>1.2 and abs(Y)<1 accounts for about 87.70% of intermittency and 95.51% of transition-Reynolds squared residual. These boxes are diagnostic partitions, not new acceptance regions or corrected chord definitions.

Maximum absolute transition-Reynolds residual is 0.09355831 at approximately (X,Y)=(4.96176,-0.049878). Maximum intermittency residual is 3.625659e-5 at approximately (16.20039,0.606144). The maxima are far downstream of the airfoil. A global residual failure is therefore dominated by downstream scalar transport at this snapshot; it does not by itself identify an airfoil-boundary-layer defect. This does not prove near-body convergence or excuse the separately observed drag drift.

## Mesh screen

The mesh has 146,672 quadrilaterals and 147,496 nodes. Input cell winding is consistently clockwise; negative raw determinants would consequently be a convention effect. The corner determinant metric is explicitly normalized by each cell's signed-area orientation and verified on clockwise and counterclockwise analytic rectangles, concave and degenerate examples.

The minimum winding-normalized scaled corner Jacobian is 0.71968, with zero nonpositive corner-metric cells. The maximum longest-to-shortest edge ratio is 583.61; the median is 8.85. Large edge ratios are expected in anisotropic boundary-layer grids and do not establish invalidity. Cells incident to the largest transition-Reynolds residual have minimum scaled corner Jacobian about 0.99999 and maximum edge ratio about 10.24. A badly shaped cell at the dominant hotspot is not supported by this geometric screen.

This is not a mesh-independence, global overlap, orthogonality, wall-resolution or CFD mesh-certification result. Output coordinates have ASCII precision; hotspot mesh nodes are located by nearest coordinate within the checked matching tolerance.

## Decision

The evidence directs the next investigation toward downstream transition-field evolution and its coupling to force drift, rather than another blind linear-cap change or immediate blame of a degenerate hotspot cell. Measure regional residual and state evolution over a controlled interval, and determine whether the concentration moves, decays or persists. Preserve the original global screen while investigating its relation to force accuracy; do not silently replace it with a smaller region to pass the case. Mesh/wake resolution or unsteady applicability may still require separate studies, and a single snapshot cannot identify a physical instability or final root cause.

The residual maps were inspected, source and export fingerprints are checked, and 31 focused SU2 tests pass. No polar, mesh qualification or actual-CAD performance is released.
