# Native CAD dependency findings

Superseding recheck: **ANOMALY_RECHECK.md**. Dedicated PickPoints extraction has now recovered and validated all three loft correspondence chains. The earlier connector limitation below describes the previous extraction attempt. Native rounded joins are verified tangent, all10 solid bodies have zero reported faults, all12 expected arm interfaces touch, and the3 overlaps are lower-arm/blade penetrations. See `native_anomaly_summary.json` for current checked data.

2 November 2026. Read-only macros were executed inside SolidWorks against the separate inspection copy. Feature dialogs were cancelled; source parts were not saved or changed.

## 1. Meaning of 98 mm: resolved

The native annotation attachment objects supply two sketch points. The first is the shared sharp corner of the two circular arcs, on the helical guide. The second equals the middle of the three native spline fit points. Their Euclidean separation is 98 mm in all three sketches.

| Profile | Native dimension | Distance verified (mm) |
|---|---|---:|
| Top, Sketch4 | D2@Sketch4 | 98.0000000000 |
| Middle, Sketch7 | D4@Sketch7 | 98.0000000000 |
| Bottom, Sketch9 | D1@Sketch9 | 98.0000000000 |

Thus the native relationship is `norm(F_middle - G_sharp) = 98 mm`. It does not specify the spline's endpoint tangents, its other points, the arc centres or the whole contour. Equal 98/R100/R170 labels cannot establish identical profiles. Do not substitute 98 mm for an independently defined aerodynamic chord without checking the chosen chord convention.

## 2. Joining spline extraction: resolved

Native ICurve spline parameters are now available for all three profiles: degree 3, non-rational XYZ control points in the sketch plane. Sketch4 and Sketch9 each have five control points and nine knots. Sketch7 has six control points and ten knots. This is a concrete difference in their mathematical representation; control-point count alone is not a measure of shape difference.

Evaluation of these coefficients agrees with the separately captured 201 native API samples per spline to less than 8.3e-13 mm. The profile-placement code now uses these coefficients rather than the DXF joining splines. The two circular arcs retain their analytic DXF definitions, previously checked against native exported boundary geometry.

Evidence: `source_sketches/native_detail.txt`, `native_profile_api_audit.txt`, and `native_construction_details.json`. Run `python tools/process_native_detail.py`, then `python profile_placement.py` to reproduce the coefficient and placement checks. These checks do not create a new loft solid.

## 3. Loft dependencies: confirmed; connector numbers still open

Both the native API and Edit Feature agree: Loft2 has three ordered profiles (Sketch4, Sketch7, Sketch9) and one guide (Helix/Spiral1). The UI shows guide influence To Next Guide, no centreline, start/end None, Merge tangent faces enabled, Merge result disabled, and Micro tolerance disabled. Showing all connectors displays two connector chains across the three sections. No connector was dragged or reset.

The API extraction successfully reads profile and guide lists, but does not return the connector locations. Selection-point queries produced no connector records. Therefore the exact numerical connector definition is not yet recovered. The surface seams in an IGES export must not be assumed to be those user-interface connectors.

For the next reconstruction, use explicit correspondence between matching contour landmarks, build a separate test loft, and compare its complete surface with the frozen native NURBS reference. A new loft remains unverified until that comparison passes. The existing exact NURBS reproduction is unaffected.

## 4. Supports: attachment mechanism resolved

Boss-Extrude3 uses Sketch18, a 30 by 8 mm section on Plane5. Its From condition is Sketch Plane. Both Direction 1 and Direction 2 use Up To Surface. The UI highlights a blade face for Face<1> and a hub face for Face<2>; the API parent list independently contains Loft2 and Boss-Extrude2. Merge result is disabled. There is no fixed arm-length dimension in this definition.

The support dependency chain is:

`Right Plane + Axis1 -> Plane4 (70 degrees) -> Plane5 (63 mm offset) -> Sketch18 (30 x 8 mm)`

`Sketch18 + blade face + hub face -> two-direction arm extrusion`

`arm -> copy translated 300 mm along Y -> copy rotated 90 degrees about Axis1`

`blade + arm bodies + hub-pattern body -> circular body pattern (3 instances)`

Plane3 has a 63 mm offset parameter and supports Sketch11; Boss-Extrude2 has an 18 mm extrusion parameter, and its sketch has 45 mm and 6.5 mm diameter values. LPattern1 references Boss-Extrude2 and Axis1, with 300 mm spacing and two instances. These are native dimension/dependency records; the previous exported-solid measurements remain the reference for final world-coordinate extents. In particular, a plane offset must not be called a world height without its reference orientation.

The copied upper arm is a rigid body copy. Its translation and rotation match the present helix numerically, but no equation linking those native features has been established. A parameter change therefore requires recomputing and validating both attachments. The guide formula `delta_theta = 360 * delta_y / pitch` supplies angular change; it alone does not guarantee the copied arm will terminate at the altered blade surface.

## 5. Auxiliary sketches: dependency clarified

Sketch8 is a 268 mm circle sketch on Top Plane. Sketch9 depends on Sketch8 and the helix, so Sketch8 must not be deleted as unused. Sketch10 depends on Plane1. It does not appear in Loft2's native profile or guide lists. This audit does not establish every sketch relation or prove that Sketch10 has no other use.

## Remaining implementation gate

The 98 mm ambiguity and native spline coefficients are resolved. The support termination mechanism and feature dependency chain are resolved. Exact native connector numbers remain open, and a separately generated three-profile loft plus its supports has not yet passed a native CAD comparison or parameter-perturbation check. No optimisation dataset should be labelled geometrically validated on the basis of these extraction checks alone.

API references used for extraction: [GetControlPoints](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISplineParamData~GetControlPoints.html), [GetKnotPoints](https://help.solidworks.com/2024/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISplineParamData~GetKnotPoints.html), and [release loft selection access without modification](https://help.solidworks.com/2026/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.ILoftFeatureData~ReleaseSelectionAccess.html).
