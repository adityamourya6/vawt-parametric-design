# CFL200 endpoint residual localization

Completed 2026-11-19. **The isolated export is verified; outer convergence and aerodynamic accuracy remain unqualified.** This study identifies where the stored algebraic residual is concentrated, not why it persists.

## Scope and preserved state

One diagnostic update starts from a copy of the protected continuous301 native endpoint at lineage602 and ends at probe lineage603. The original source config, history, restart, wall output, run receipt, compressed mesh and analysis hashes remain unchanged. The probe retains CFL200, linear cap200, LU_SGS, target1e-6 and the original physics, mesh and flux settings. Only ITER and the volume/surface output request differ. It completed one finite history record with zero flow, turbulence or transition linear-target misses.

This is an additional update, not read-only extraction. Stored residuals represent the solver's algebraic RHS stage; exported solution/primitive fields can represent different update/cache stages. The five tagged SU2 v8.6.0 source excerpts and identities in source_audit.json document these limits. Consequently, reconcile volume residuals to the same probe history, not to the source's last history record. No coefficient or polar is released.

## Independent numerical reconciliation

All 175,775 exported nodes map uniquely to the input mesh. Maximum coordinate discrepancy is 6.84446e-6 chord, within the registered 1e-5 tolerance for rounded ASCII coordinates. Mesh, executable, native input and reconstructed nodal-area identities are pinned in experiment.json and exports.json. The nodal areas come from the previously verified median-dual reconstruction; they are not a direct runtime-area export.

For each field, the monitored norm is log10(sqrt(sum(R_i^2)/N)). Acceptance requires agreement with the same probe history within 1e-6 log units.

| Field | Exported log10 RMS | Probe history | Export minus history |
|---|---:|---:|---:|
| Density | -7.89496973250 | -7.894969724 | -8.50e-9 |
| Intermittency | -6.24497576782 | -6.244975763 | -4.82e-9 |
| Transition-Re | -1.68201946027 | -1.682019463 | +2.73e-9 |

All three pass. The original force/residual stationarity screen remains failed; norm reconciliation verifies the diagnostic extraction only.

## Fixed regional contributions

Coordinates are normalized by chord. The predefined regions partition all nodes: near-airfoil is -.2<x<1.2 and abs(y)<.25; upstream is x<-.2; downstream is x>1.2; other is the complement. Regional raw contribution is sum(R_i^2 in region)/sum(R_i^2), not a percentage of physical error.

| Field | Near airfoil | Upstream | Downstream | Other |
|---|---:|---:|---:|---:|
| Density | 99.3446% | 0.0019% | 0.6519% | 0.0016% |
| Intermittency | 21.4269% | 0.0883% | 78.4653% | 0.0195% |
| Transition-Re | 0.0075% | 3.2622% | 96.3957% | 0.3347% |

The near-airfoil region contains 173,616 nodes (98.7717% of nodes) but only 0.0228341% of the total assigned nodal area. Regional area fractions assign whole nodal areas by node position, rather than clipping geometric cells to region boundaries.

## Exploratory hotspot drilldown

These post-export boxes follow existing historical hotspot definitions. They may overlap and are not new acceptance gates. No additional CFD run or threshold fitting was used.

- The trailing-edge box .95<x<1.05, abs(y)<.05 contains **99.3078% of density squared residual**. Its ten largest nodes alone contribute **83.1715%**. The maximum is at (1.002040, .005397794), mesh node98716, signed residual -2.560196e-6. Its nearest wall-node distance is .00442596 chord, so it is not a wall node. Minimum incident scaled-corner metric is .98349 and maximum incident edge ratio is 3.90119. These shape metrics do not indicate an inverted-cell problem at that node; they do not establish adequate resolution, discretization accuracy or cause.
- Intermittency's maximum is at (9.968014, .1906765), signed residual +5.911823e-5. Its downstream contribution splits into 49.0479% within abs(y)<1 and 29.4174% outside that corridor, both percentages of the total field squared residual.
- Transition-Re's maximum is at (7.001046, 1.852246), signed residual -4.039348. Its downstream contribution splits into **29.4185% within abs(y)<1 and 66.9772% outside**. Thus downstream concentration is not confined to the narrow wake corridor. Its ten largest nodes contribute 44.5288% of the total.

Nearest wall-node distance is a discrete proximity measure, not exact surface-normal distance. Raw residual amplitudes across different equations are not directly comparable physical errors.

## Why normalization matters

Two alternative diagnostics are retained: point RMS of R/A, and area-weighted RMS of R/A = sqrt(sum(R_i^2/A_i)/sum(A_i)). Their corresponding regional squared contributions normalize their own sums. They do not replace the monitored raw norm or original convergence thresholds.

For the area-weighted R/A diagnostic, near-airfoil shares become 99.9999983% for density, 99.8654% for intermittency and 92.7784% for transition-Re; the latter downstream share falls to 6.8156%. Small near-wall nodal areas strongly change this emphasis. Both descriptions are mathematically reproducible, but neither identifies physical error or proves a failure mechanism.

## Verification and retained evidence

Four focused tests pass: config-only changes and duplicate-option rejection; an analytic alternative-norm fixture and mismatch rejection; independent NPZ-to-history RMS and partition checks; and protected source/native-copy/lineage/no-label checks. The compressed volume, surface, mesh and diagnostic arrays have SHA256 receipts. The raw volume and mesh are ignored by Git and can be recovered from the retained archives. The native input copy and probe config/history/log/run receipt are retained.

All three generated figures were visually inspected:

- regional_shares.png: monitored and alternative regional shares.
- spatial_residuals.png: full-domain and near-airfoil maps, with a shared scale within each field. Color clipping affects display only; norms use every value.
- density_peak_mesh.png: incident mesh and ten largest density-residual nodes near the trailing edge.

Reproduce analysis and checks from the repository root:

```powershell
python -m aero.e387_cfl200_residuals analyze output/e387_cfl200_residuals/20261119/end602
python -m unittest discover -s tests -p 'test_e387_cfl200_residuals*.py' -v
python -m tools.plot_e387_cfl200_residuals output/e387_cfl200_residuals/20261119/end602
```

## Next decision

Audit the trailing-edge flow/discretization and downstream transition-transport mechanisms using the archived fields and tagged source before registering another solver experiment. A controlled recovery test must specify one hypothesis, bounded cost and unchanged original convergence gates. Do not infer rotor-CAD defects, physical unsteadiness or a need for another blind CFL increase from this spatial snapshot. Credible reference and actual-section polars remain prerequisites for qualified DMS labels; unsteady wake and selected rotor CFD remain downstream. AC stays deferred.
