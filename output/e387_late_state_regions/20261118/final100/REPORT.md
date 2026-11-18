# Final-100 saved-state regional analysis

Date: 2026-11-18. Read-only analysis of both completed matched-CFL branches, using native snapshots at completed branch updates 201 and 301 (lineage 1610 and 1710). No new CFD is run.

## Method and identity

Native state identities match the completed comparison, coordinates are identical between each pair, and unique native-to-mesh mappings are distance-checked. The decompressed mesh hash matches the mesh used to derive the existing nodal dual areas; the area-array SHA-256 is checked. Source native files remain unchanged and the completed comparison identity is pinned in analysis.json.

Four fixed regions reuse the earlier diagnostic definitions: near-airfoil (-0.2 < x < 1.2, abs(y) < 0.25), upstream (x < -0.2), downstream (x > 1.2), and the remaining nodes. Regions partition all nodes; nodal dual areas are assigned by node location rather than geometrically clipped.

For each field and region, relative change is sqrt(sum A_i ||q301-q201||^2 / sum A_i ||q201||^2). Point-weighted results use A_i = 1. The reported domain share is sum_region A_i ||delta q||^2 / sum_domain A_i ||delta q||^2. It is a squared-change norm, not physical energy, algebraic residual contribution, error versus truth or a causal measure.

## Regional observations

| Area-weighted regional relative L2 change | CFL 2 | CFL 5 |
|---|---:|---:|
| Near-airfoil velocity | 0.4108% | 0.8014% |
| Near-airfoil intermittency | 3.6074% | 4.1298% |
| Near-airfoil transition Reynolds number | 2.5658% | 5.4122% |
| Downstream omega | 5.1557% | 16.2847% |

The transition Reynolds number here is an evolving transition-model variable; the prescribed freestream Reynolds number has not changed. These results show continued near-airfoil and downstream state evolution during the final 100 pseudo-iterations. They do not supply a release threshold or diagnose why the solution is evolving.

## Why the normalization matters

The near-airfoil region contains 173616 of 175775 nodes (98.77%) but only 0.02283% of assigned domain area. Regional relative changes and shares of the domain squared-change norm answer different questions.

The downstream region accounts for 95.60%/97.73% of area-weighted squared intermittency change and 95.02%/88.67% of transition-Re change for CFL 2/5. Conversely, the near-airfoil region accounts for 99.89%/99.66% of squared omega change even though downstream omega has a larger regional relative change. Field magnitudes, initial norms and region areas differ. A single largest percentage cannot identify the cause or justify ignoring the wake, wall region, or other equations. These state metrics also cannot locate the history residual without an explicit residual-field check.

## Decision and next diagnostic

The retained states support examining both near-airfoil transition/boundary-layer evolution and downstream transport. Next export spatial flow and transition residual fields from the known checkpoints in an isolated documented probe; verify their storage stage and normalization against the monitored residual before selecting a numerical repair hypothesis. Mesh and boundary-condition diagnosis require separate evidence. No further long extension, modified physics or optimizer label follows from this analysis.

## Verification and reproduction

Four region-partition/provenance/archive tests pass, including strict box-boundary handling, source hashes, node/area partitions, normalized squared-change shares and explicit non-promotion. The regional-change figure was visually inspected. Run python -m aero.e387_late_state_regions <completed-comparison-root> <new-output-directory>, then python -m tools.plot_e387_late_state_regions <output-directory>. These are software and saved-state consistency checks; aerodynamic validity, qualified coefficients and actual-design eligibility remain unreleased.
