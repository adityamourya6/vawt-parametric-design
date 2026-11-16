# NASA measured-contour boundary-layer mesh pilot

## Selected development mesh

**Pilot16 passes the declared geometric/development checks.** It is a separate fixture built from the measured Table I section at the reported span station. The original tutorial and native VAWT CAD are unchanged. This is not a CFD-qualified mesh, experimental validation or a released polar point.

| Property | Result |
|---|---:|
| Nodes / cells | 175,775 / 252,226 |
| Quadrilaterals / triangles | 96,874 / 155,352 |
| Airfoil / farfield boundary segments | 2,354 / 96 |
| Minimum winding-normalized corner quality | 0.20210 |
| Cells below the 0.1 development target | 0 |
| First wall-cell normal height, range | 9.9999566e-6 to 1.0000000e-5 chord |
| Sampled reference-to-wall maximum distance | 2.03448e-6 chord |
| Sampled wall-to-reference maximum distance | 1.93946e-6 chord |
| Connected fluid components / annular Euler characteristic | 1 / 0 |
| Cell-area sum / boundary-defined fluid area | 2825.3578514552 / 2825.3578514555 |

The development targets are minimum normalized corner quality >=0.1, sampled two-way wall/reference distance <=1e-5 chord, and maximum first normal height <=1.05e-5. They are local pilot criteria, not universal accuracy standards. All wall segments have adjacent quadrilateral cells. Convexity, manifold edges, opposite directed shared edges after winding normalization, marker closure/connectivity and full boundary coverage pass. Wall resolution still requires solved y+ and refinement of forces/transition behavior.

## Geometry discretization correction

The authoritative geometry is the declared measured/distance PCHIP through Table I, with its finite cap. The earlier 801-parameter-point coordinate export is only a polygonal evaluation. A separate refinement check finds its maximum sampled matched-parameter linearization error is **1.30086e-4 chord**, concentrated near the nose. Its area-refinement check did not establish local geometric accuracy. This corrects that limitation without changing the table or PCHIP equation.

The corresponding errors at 16,001 and 32,001 regular parameter points (plus original knots) are 6.80528e-7 and 1.76724e-7. The selected mesh therefore uses the 16,001-point evaluation before controlled wall sampling and smooth Gmsh interpolation. `refined_reference.csv` preserves that input. Its actual exported wall is checked against the refined reference, rather than judged solely against the coarse legacy polygon. Historical polygon comparisons remain in each earlier pilot's inspection; they are not a mathematical-curve accuracy claim. These are sampled diagnostics, not continuous Hausdorff bounds or manufacturing uncertainties.

The mesh preserves the nominal Table I frame and finite trailing edge. The small nonzero sampled minimum X reflects wall discretization; it is not an automatic chord rescaling. Source-table precision, interpolation choices and the single measured span station remain physical-geometry limitations.

## Construction and rejected attempts

Pinned Gmsh 4.15.2 creates the measured/distance body and straight cap within a circle of radius 30 nominal chords centered at (0.5,0). The selected boundary-layer field uses initial height 1e-5, growth ratio 1.1 and maximum thickness 0.005. The surrounding near-body size is 0.001 with recorded distance/wake grading. A thinner quad region plus a finer surrounding triangular region was necessary to improve the transition cells. This does not establish that the mesh resolves the entire physical boundary layer or transition bubble.

All 16 development attempts are retained in `campaign.json`, with native meshes losslessly compressed where they exist. These are meshing trials, not 16 aerodynamic or rotor-design evaluations. Early attempts exposed forced small wall segments, coarse outer-layer transitions, interpolation-export error and Gmsh API/serialization constraints. Pilot05 fails the directed-edge fold check. Pilot08/09 fail preparation/serialization; pilot10 extrudes inward and fails geometry checks. Other pilots miss the unchanged development targets.

The first checker treated clockwise cell ordering as inversion. This was corrected: valid winding differences are normalized for inspection, while convexity, directed-edge consistency and area checks still reject foldovers. Pilot11 illustrates valid clockwise layer connectivity but still fails the quality target. The new `inspection.json` files supersede those particular old checker verdicts; original `mesh_report.json` files remain as historical run records. No invalid mesh was repaired by silently reordering folded cells.

## Reproduction and verification

`reproduction.json` records the selected command, generator snapshot, input and tool identities. `mesh.geo_unrolled` preserves the geometry/fields; Python replay is needed for the wall-size callback. Topological extrusion attempts also require their recorded Python construction because those Gmsh entities do not serialize as ordinary GEO. Archive manifests verify compressed and original native-mesh bytes. Raw rebuildable mesh copies are ignored; the compressed native files are retained.

47 focused SU2/E387 tests pass, including analytic annulus checks, clockwise-connectivity normalization, bow-tie rejection, distance/resampling checks, compressed-reader checks, selected-mesh replay and every mesh archive's hashes. The final wall/nose/cap figure was inspected. The legacy export sampling limitation is recorded explicitly rather than hidden by changing the distance tolerance.

## Next release gates

Perform a one-update, pinned-SU2 import/preprocessing/finite-history probe on the selected mesh after checkpointing this milestone. That verifies software compatibility only. Numerical convergence, solved wall/transition resolution, mesh/domain and geometry sensitivity, inflow/transition matching, moment conventions and comparison with experimental uncertainty remain outstanding. The 0.005 layer region and 30-chord outer boundary are pilot choices to test, not accepted final settings. Only after that benchmark qualification should actual-section polar coverage and DMS performance labels be released. AC remains deferred.
