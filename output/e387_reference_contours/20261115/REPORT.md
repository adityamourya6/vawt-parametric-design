# Separate Table I contour candidates

Four explicit reference contour candidates are exported: NASA design and measured coordinates, each with distance and centripetal parameterizations of componentwise PCHIP. These alternatives expose one interpolation sensitivity; they are not four independent experiments or measured surfaces. No version is yet promoted as an aerodynamically qualified benchmark.

The body follows upper trailing edge -> leading edge -> lower trailing edge. A straight segment closes each finite trailing edge. All 56 unique printed table points are retained in each export (the LE appears in both original table sides); the 57th original entry duplicates that LE. Each export has 856 points including closure. The stored nominal reference is x/c from 0 to 1, z/c as tabulated, quarter chord at (0.25,0); no rotation or inferred geometric-chord renormalization is applied.

| Candidate | TE gap / nominal chord | Area / nominal chord squared |
|---|---:|---:|
| Design, distance parameter | 0.00166 | 0.05741046 |
| Design, centripetal parameter | 0.00166 | 0.05741424 |
| Measured, distance parameter | 0.00245 | 0.05732989 |
| Measured, centripetal parameter | 0.00245 | 0.05733320 |

PCHIP interpolates the coordinate components along cumulative segment distance raised to power 1 or 0.5. It preserves the table ordinates without fitting new measured data. Both branches are monotone in X, have positive vertical separation away from the shared LE, and form a positive-area finite-edge contour. The separation check includes the union of all exported branch vertex X coordinates, so it checks every breakpoint of the polygonal thickness function.

Doubling the body sampling from 801 to 1601 changes enclosed area by less than 0.01% in each candidate. This is a sampling check, not evidence of aerodynamic grid independence. Piecewise-cubic interpolation is C1; curvature, continuous nose shape and the sparse trailing-edge interval remain modeling choices. The measured contour describes the report's one span station, not the entire manufactured wing. No allowance for measurement uncertainty is fabricated.

Verification: reference identity, original-knot interpolation (maximum error about 2.2e-16 before exact knot replacement), closure, finite edges, monotone branches, noncrossing exported thickness, area refinement, archived export hashes and replay checks pass. The full-section/LE/TE plot was inspected. Tests preserve false CFD-mesh and aerodynamic-validation flags. Native VAWT CAD, tutorial mesh, solver inputs and convergence criteria are unchanged.

Next generate a separately identified boundary-layer mesh from a declared candidate. Start with measured/distance as the proposed nominal reconstruction of the reported measured station; retain design and interpolation alternatives for sensitivity checks. Record boundary/cap identity and explicit nominal reference quantities before numerical qualification. Assess solved wall resolution, convergence, mesh/domain and geometry sensitivity before comparing with NASA forces. No polar generation or optimization labels are authorized by these geometric checks alone.
