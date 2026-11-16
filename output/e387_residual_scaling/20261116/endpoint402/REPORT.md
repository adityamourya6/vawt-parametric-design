# Residual scaling on the measured E387 hybrid mesh

## Finding and correction of interpretation

**The raw hotspot map does not support an outer-domain-only diagnosis.** Once the residual is divided by reconstructed nodal area and its square is area-weighted, about 99.95% of density and 99.96% of intermittency measure is near the airfoil. Transition-Reynolds remains distributed: 16.50% near the airfoil, 21.13% upstream and 54.45% downstream.

The previously reported raw shares remain numerically correct. What changes is their interpretation: coarse/fine cell scaling strongly affects the ranking. Small near-airfoil share in the raw SU2 norm cannot be treated as evidence of near-wall convergence. No residual threshold or aerodynamic eligibility gate is relaxed.

## Pinned-source audit and reconstruction

The retained source audit identifies and hashes SU2 v8.6.0 files. `CFlowOutput`/`CFlowCompOutput` export `LinSysRes`; `CSolver` accumulates squared residuals and divides by the domain-point count before taking the square root. The implicit scalar path adds volume/dt to the Jacobian, reverses RHS sign and forms residual reductions without an area division at that stage. These source observations are consistent with the already demonstrated export/history RMS match. They are source-tag evidence, not a claim of independently proving the executable's build provenance.

`CPhysicalGeometry::SetControlVolume` constructs 2D median-dual areas from triangles connecting a mesh vertex, edge midpoint and arithmetic-mean element center. The reconstruction follows this algorithm for both triangles and quads; it does not simply assign every quad one quarter of its area. A trapezoid unit fixture explicitly checks the unequal vertex shares. The case is planar, nonperiodic and nonaxisymmetric.

All 175,775 nodal areas are positive. The reconstructed dual and primal area sums both equal 2825.357851455529. Nodal areas range from 3.34105e-11 to 4.45211, spanning more than eleven orders of magnitude. The native-node area array and mesh identity are retained. This is an algorithmic reconstruction with analytic/conservation checks, not direct runtime export of every SU2 nodal volume.

## Three distinct diagnostics

With raw algebraic residual R_i and dual area A_i:

1. Original point RMS: sqrt(sum(R_i^2)/N).
2. Point RMS of residual per area: sqrt(sum((R_i/A_i)^2)/N).
3. Area-weighted RMS of residual per area: sqrt(sum(R_i^2/A_i)/sum(A_i)).

The added norms have different scaling and must not be compared numerically against the original -13/-6 thresholds. No release tolerances are adopted for them. The second norm heavily weights fine points; the third weights balance density by represented area. Neither is error against an exact or measured solution.

| Near-airfoil share of squared measure | Raw point | Per-area point | Per-area, area-weighted |
|---|---:|---:|---:|
| Density | 2.3649% | ~100% | 99.9515% |
| Intermittency | 11.2547% | ~100% | 99.9614% |
| Transition Reynolds | 0.008619% | 99.9995% | 16.4950% |

Regions use the prior definitions: near airfoil is -.2<x<1.2 and abs(y)<.25; upstream x<-.2; downstream x>1.2; other is the remainder. Area is assigned by the node's region, not geometrically clipped at the box boundary. The near-airfoil box represents only about 0.02283% of total domain area despite containing most nodes.

The largest residual per area is close to the upper trailing edge: density and transition-Re at approximately (0.9991323,0.0015705), intermittency at (0.9991412,0.0016472). These are different from the raw maxima many chords away. Location/scaling does not establish a defective cell or a physical cause; both spatial resolution and changing state need further checks.

## Verification and next step

61 focused SU2/E387 tests pass. New tests cover exact triangle/trapezoid median partitions, reversed winding, unsupported cell rejection, constant balance-density invariance, regional weighting, positive nodal areas and global conservation. Source excerpts and the norm-comparison figure were inspected. No CFD rerun, mesh change, physical-input change or source-data overwrite was needed.

Next compare the saved native states at lineage updates 301 and 401 on the same coordinates, including near-airfoil and outer regions, using both point and area-weighted changes. This can determine whether the outer field and the near-wall field are still evolving without choosing a new CFL or relaxing convergence. Actual-CAD polars, DMS optimization and unsteady-wake qualification remain downstream; AC is deferred.

Primary source files are pinned in `source_audit.json`, including [geometry construction](https://github.com/su2code/SU2/blob/v8.6.0/Common/src/geometry/CPhysicalGeometry.cpp), [2D subareas](https://github.com/su2code/SU2/blob/v8.6.0/Common/src/geometry/dual_grid/CEdge.cpp), [scalar implicit preparation](https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/include/solvers/CScalarSolver.inl) and [RMS reduction](https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/src/solvers/CSolver.cpp).
