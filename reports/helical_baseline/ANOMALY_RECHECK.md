# Native CAD anomaly recheck

2 November 2026. Reference: the separate `source_sketches/current_rotor_before_verification.SLDPRT` inspection copy. Designer specification sheet was not used as geometric evidence. Read-only native APIs and temporary body copies were used; no document geometry was changed or saved.

## Findings and disposition

| Earlier doubt | Native evidence from this recheck | Disposition |
|---|---|---|
| Three unexplained internal overlaps | Tested all 45 pairs of the 10 rotor solids. Three positive intersection volumes:3.298001,3.296327,3.297206 mm3. Every result is a lower arm/blade pair. | Located and classified. They are joint penetrations, not duplicate shafts. Whether to retain penetration or make conformal joints is an export/preparation decision, not an unresolved body identity. |
| Detached arms or missed hubs | All six arms have zero minimum distance to the central shaft/hub solid and their respective blades, within1.7e-13 mm. | No detached arm found. Zero distance proves at least a common point, not full matching interface coverage or a structural bond. |
| Invalid solid bodies | Native IBody2.Check3 returns fault objects with zero faults for all 10 bodies, with no API errors. | Passed this native body-validity check. This is not a simulation or whole-assembly mechanism validation. |
| Rounded profile joins have tangent discontinuities | Each profile has three active tangent relations. Native cubic derivatives at both rounded joins align with the analytic arc tangent lines within1.3e-6 degrees; endpoint separation is below1.9e-10 mm. | Earlier DXF-based rounded-end smoothness concern is withdrawn. Native joins are tangent to numerical precision. Curvature continuity was not established by this test. |
| Exact loft connector mapping unknown | Dedicated LoftFeatureData.PickPoints extraction returns three chains of three points, in Sketch4 -> Sketch7 -> Sketch9 order. They match sharp corners, R170 arc/spline joins and R100 arc/spline joins. All9 landmark residuals are below1e-7 mm. | Resolved. Earlier UI count of two chains was incomplete. Raw world coordinates and checked correspondence are now stored. |
| Broken/dangling profile references | Profile relation filter counts: zero dangling, zero overdefining and zero broken relations in Sketch4/7/9. Two external relations in each. Middle and bottom contain active Pierce relations(type40) at the sharp guide corners. | No broken/dangling relation found in these profiles. Underdefinition is a separate issue. |
| Equal98/R100/R170 values imply identical profiles | Native spline coefficients differ; analytic arc spans and arc-centre spacing differ. Sampled rigid registration to the top profile gives RMS0.490 mm for bottom and1.157 mm for middle. | Preserve the three actual profiles for reproduction. A shared master profile would be an intentional design change. Registration is a local sampled fit, not an exact global shape-distance bound. |
| Model updates automatically when helix changes | Native equation manager contains0 equations. Sketch18 has only two distance relations, sizing30 and8 mm; no other sketch relations returned. Three-profile sketches were previously observed as underdefined. | Current part is not yet a robust optimisation parameter model. Encode placement and dependent relationships explicitly, then perturb/rebuild/check. A zero equation count does not negate existing geometric parent references. |
| Sketch10 role | Native GetChildren returns no children; it has zero sketch relations and is not a Loft2 profile or guide. | No downstream use found in this audit. Leave it in the preserved source; it need not be a reconstruction input unless another dependency is discovered. |

## Exact overlap pairs

| Body1 | Body2 | Intersection volume(mm3) |
|---|---|---:|
| CirPattern1[7], blade | CirPattern1[1], lower arm | 3.298001 |
| CirPattern1[2], lower arm | CirPattern1[8], blade | 3.296327 |
| Body-Move/Copy2, lower arm | Loft2, blade | 3.297206 |

Lower/upper classification uses world-coordinate body bounds, not the feature label. Body names can survive later move/copy operations. The central shaft and hubs form body Boss-Extrude4 in the final part; there is one such final central body. The10 solids consist of 3 blades, 6 arms and that central body. There is no positive volume intersection between separate arm and central bodies; their native minimum distance is zero.

## Why the lower intersections are plausible

The arm is initially terminated against selected blade/hub surfaces, then another arm is obtained by rigid body copy/move. The lower blade section is not guaranteed to be a rigid image of the upper attachment region because this is a three-profile guided loft. That construction is a plausible explanation for copied-end mismatch. The pairwise intersection test establishes the locations and volumes; it does not by itself prove the exact causal feature edit. Do not label the overlaps deliberate weld allowances without designer intent.

For a generator, define both arm stations from their target blade/hub surfaces, or explicitly trim/union the result. Avoid assuming a copied arm's endpoint remains exact after changing twist or profile shape. No repair was made during this inspection.

## Loft correspondence recovered

1. Chain0: shared sharp arc corner on the guide at all 3 heights.
2. Chain1: R170 arc to joining-spline junction at all 3 heights.
3. Chain2: R100 arc to joining-spline junction at all 3 heights.

This closes the missing source connector-data question. It does not prove that a new CAD kernel or new SolidWorks feature will reproduce the original surface. The next implementation gate is still a separate reconstruction of the native three-profile guided loft, surface comparison against the frozen NURBS reference, and individual parameter-perturbation tests.

## Remaining scope

- Establish reproducible dependent parameter relationships for profile placement and both arm stations.
- Rebuild the blade using the recovered profiles, guide and connector chains; compare its full geometry.
- Prepare a chosen union/shared-topology representation and verify interfaces for the intended CFD workflow.
- Whole-assembly rotation, base clearance, bearing details and material properties are not certified by this rotor-part audit.

No CFD performance or optimisation claim follows from these CAD checks.

## Reproducible evidence

Raw native output: `source_sketches/native_anomaly_audit.txt`, `native_body_contacts.txt`, `native_loft_pickpoints.txt`.

Machine-readable summary: `native_anomaly_summary.json`.

Run `python tools/summarize_native_anomalies.py` to check the 10 zero-fault bodies,45 Boolean pairs, 45 distances, 12 touching interfaces, 3 intersections, rounded profile joins and all 9 loft correspondence points. The native outputs were captured using `tools/audit_anomalies.swb`, `audit_body_contacts.swb` and `audit_loft_pickpoints.swb`.

API method references: [loft pick-point chains](https://help.solidworks.com/2016/english/api/sldworksapi/Get_Loft%27s_Pick_Points_Example_VB.htm), [temporary-body Boolean intersections](https://help.solidworks.com/2011/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IBody2~Operations2.html), [native minimum distances](https://help.solidworks.com/2021/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.imodeldoc2~closestdistance.html), and [body-fault check](https://help.solidworks.com/2014/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IBody2~Check3.html).
