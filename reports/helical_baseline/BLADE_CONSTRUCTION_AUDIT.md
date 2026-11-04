# Blade construction audit before parametric generation

Newest native audit: **ANOMALY_RECHECK.md** resolves the exact loft connector chains, profile tangency and internal overlap identities. Earlier unresolved and DXF-based smoothness statements below are historical and superseded.

Latest status: see **NATIVE_DEPENDENCY_FINDINGS.md** in this directory. Subsequent native API extraction resolved the 98 mm attachment points, recovered all three native spline coefficient sets, and established the two-direction Up To Surface arm construction. The earlier unresolved-status paragraphs below are retained as inspection history and are superseded by that report. Profile placement now uses native joining splines. Exact numerical loft connectors remain unresolved.

## Native curve cross-check, 2 November 2026

The read-only native sketch API audit captured 201 evaluations per underlying curve and three spline fit points per profile. `tools/verify_native_profile_samples.py` compares the joining spline samples with the fresh IGES end boundaries and DXF outlines. At Sketch4 the maximum sampled native-to-IGES nearest distance is 0.00006377 mm, versus 0.41015314 mm to the DXF spline. At Sketch9 these are 0.00006555 mm and 0.26053746 mm. IGES reference curves were sampled at 100001 points; these values are sampled checks, not continuous global error bounds.

This localizes the significant export discrepancy to the DXF representation of the joining spline. Use the native/IGES geometry as the baseline. Existing DXF-derived placement outputs are provisional for the rounded connector and must not be used as an exact blade reconstruction. Earlier DXF tangent screening also must not be interpreted as native tangent discontinuities.

The native arc API exposes complete underlying circles through GetEndParams, so this comparison deliberately excludes them. The middle profile has no end cap and is not covered by this end-boundary test. Expanded macro attempts did not produce a new audit file; native spline coefficients and dimension attachment references remain unresolved. The 98 mm value is a driving dimension D2@Sketch4, with no text override observed; its exact attached entities have not been established. No source CAD geometry was changed or saved during this inspection.

Machine-readable evidence: `source_sketches/native_profile_api_audit.txt` and `source_sketches/native_profile_sample_validation.json`.

Update, 2 November 2026: helix diameter was rechecked as **255 mm**, correcting an earlier 250 mm transcription. Its radius is 127.5 mm. The shared sharp profile corner is on that guide at all three source stations. Dependent placement equations and validation are now in `output/profile_placement/README.md` and `validation.json` from the project root. The 98 mm dimension was selected and identified as D2@Sketch4; its native attachment references remain undecoded.

Date: 2 November 2026. Native feature inspection was performed on `source_sketches/current_rotor_before_verification.SLDPRT`, a separate working copy. Feature dialogs were cancelled. This records verified construction details and explicitly identifies relationships still requiring reconstruction; it is not a complete dump of every native sketch relation.

## Construction order and evidence

| Stage | Existing construction | Consequence for a generator |
|---|---|---|
| Shaft reference | Boss-Extrude1 precedes the helix and profiles. Earlier analytic extraction establishes the main 30 mm outside diameter and 410 mm blade-height reference. | Keep a stable shaft axis and datum planes; avoid references that depend on changing face numbering. |
| Helical guide | Helix/Spiral1: diameter 255 mm, height 410 mm, constant pitch 1200 mm, start angle 15 degrees, clockwise and reverse direction enabled, taper off. Diameter was rechecked directly after finding the old transcription error. | Guide radius is 127.5 mm, not the blade's outer envelope radius. Preserve the measured handedness and coordinate convention. |
| Auxiliary Plane1 | Native Edit Feature shows a first reference `Edge<1>` with Perpendicular, a second reference `Point<1>` with Coincident; Set origin on curve is unchecked. | This is a curve-normal construction plane, but it is NOT the support of any of the three Loft2 profiles checked below. Do not infer profile orientation from its presence in the tree. Exact edge/point identity and any other dependants remain unaudited. |
| Middle Plane2 | Native Edit Feature shows `Face<1>`, a 205 mm offset, Flip offset checked, Flip normal unchecked. | For a midpoint-based replacement construction, use a datum at H/2. This is a proposed robust relationship; the current UI displays a number, not a verified equation linking it to height. |
| Additional sketches | Sketch8 and underdefined Sketch10 appear before Loft2. Neither appears in its profile or guide selection lists. | Their complete dependency roles have not been established. Do not delete them on the assumption they are unused. |
| First profile | Sketch4: Edit Sketch Plane selects `Face<1>`, visibly the shaft end annulus. | It uses a planar shaft-face support rather than Plane1. Earlier geometry places the corresponding end section at the upper blade end; the exact face reference identity should be recorded in an API-level reconstruction. |
| Middle profile | Sketch7: Edit Sketch Plane selects Plane2. | Middle profile support is explicitly established. Its placement and local outline must be reconstructed, not inferred from the finished blade midpoint curve. |
| Final profile | Sketch9: Edit Sketch Plane selects Top Plane. | This is the Y=0 horizontal datum in the extracted coordinate system. |
| Profile outlines | Direct exports show two arcs (R170 and R100) plus a joining B-spline. The three sketches show 98 mm but differ in arc spans and centre spacing. All were observed as underdefined. | Preserve their complete geometry for exact reproduction, or introduce a deliberately shared master profile as a separate baseline. The displayed 98 mm is not established as the aerodynamic chord. |
| Blade solid | Loft2 profiles are ordered Sketch4, Sketch7, Sketch9. Its guide is Helix/Spiral1, influence To Next Guide. Centreline Parameters is empty. Earlier native inspection records start/end None. Merge tangent faces on; Close loft off; Merge result off. | This is a guided solid loft, not a verified constant-profile sweep. Preserve profile order, guide intersection, contour start points and connector correspondence. |
| Support features | After Loft2: Plane3, Boss-Extrude2, Axis1, LPattern1, Plane4, Plane5, Boss-Extrude3. Their full extrusion/sketch dependencies were not re-audited in this blade-focused inspection. | Earlier exported geometry gives hub and arm dimensions. Connection logic still needs to be encoded explicitly when blade radius, profile or twist changes. |
| Upper arm copy | Body-Move/Copy1 selects Boss-Extrude3, Copy on (one copy), translation X=0, Y=300 mm, Z=0. | Upper/lower arm axial separation is deliberately 300 mm. |
| Upper arm azimuth | Body-Move/Copy2 selects Body-Move/Copy1, Copy off, rotates about Axis1 by 90 degrees. | A numerical coupling to the current helix is present: 360 x 300 / 1200 = 90 degrees. This coincidence is verified; an equation linking the native features has not been verified. |
| Rotor replication | CirPattern1: Axis1, Equal spacing, 360 degrees, 3 instances, Bodies selected. Body list: Body-Move/Copy2, Boss-Extrude3, LPattern1, Loft2. | Replication applies to multiple bodies, not just the blade. Changing blade count must update associated supports and deliberately manage shared central geometry. These list names are body identifiers at that stage, not proof of duplicate shafts. |
| Final feature | Boss-Extrude4 follows the circular pattern. Earlier extraction records the lower shaft extension. | Do not include this axial extension in the 410 mm blade-height parameter. Its full feature settings were not re-audited here. |

## Geometric nuances found

### Profile dimensions do not define the complete outline

See `source_sketches/SOURCE_PROFILE_VERIFICATION.md` for exact arc spans and centre spacing. Matching 98/R100/R170 labels do not constrain the joining spline, all endpoints or relative arc placement. This explains why a generator using only those three labels would not reproduce the existing sketches.

Numerical checks of the exported profile joins found maximum endpoint separation about 0.000042 mm. This is export-level near-closure, not an established manufacturing gap. Finite-difference tangent checks at the two arc-to-spline joins suggest approximately 3 to 15 degree changes of tangent across the three profiles. These are screening measurements on DXF curve geometry, not verified native Tangent relation settings. They identify a smoothness issue to check before adopting any one outline as the master airfoil. The sharp arc-to-arc corner is intentional profile topology and must be assessed separately from rounded-end smoothness.

### Guide, profile reference and envelope are different

The corrected guide radius is 127.5 mm. The measured rotating blade envelope is approximately 137.95373 mm. The shared sharp corner lies on the guide at the three source profiles; do not place the profile midpoint there. The original native Pierce/Coincident relation record and complete numerical loft connector specification have not been decoded.

### The actual profile frame is recoverable

The three profiles use the shaft end face, the offset Plane2 and Top Plane. They should not be replaced with sections normal to a fitted blade midpoint trajectory. Plane1's curve-normal construction is not evidence that Loft2 uses guide-normal profiles. For the replacement generator, explicit horizontal planes at 0, H/2 and H provide a clear datum-based starting construction, subject to matching the source profile placement.

### Arm rotation must follow the chosen attachment definition

For a constant-pitch guide, the magnitude of angular change across axial spacing d is

`delta_theta_deg = 360 * d / P`.

At d=300 mm and P=1200 mm this is 90 degrees, matching the native move feature. Direction must follow the verified handedness. If an arm attaches to a different blade reference point rather than the guide, its final placement must be derived from that point on the generated blade, with intersection checked. The formula alone does not guarantee the arm/blade contact.

### Lofting is not constant-profile transport

Even identical input profiles at three stations do not by themselves guarantee identical intervening sections. A guided loft interpolates the surface according to its constraints and connector correspondence. Exact baseline reproduction uses the extracted NURBS reference; a mathematically constant-profile construction needs explicit section transforms and section-by-section checks.

## Required relationships before a reliable generator

1. Define the master profile completely, including the meaning and endpoints of the 98 mm dimension. Decide whether to preserve existing spline corners or enforce rounded-end tangency. This is a design change if it alters the source outline.
2. Record or replace all profile placement constraints: local axes, reference point, azimuth, guide intersection and contour seam. Quantify the first/middle/final profile transformations; do not treat the guide's 15-degree start as automatically equal to aerodynamic pitch.
3. Set datum/profile heights explicitly. Use H/2 for a midpoint when that is intended. Store pitch or total twist as independent, with the other derived: `twist_deg = 360 * H / P`.
4. Set guide handedness and angular origin from a known source point. Use the same convention for profile transforms and arm orientation.
5. Define loft topology and point correspondence. For exact reproduction preserve all three outlines; for a shared-profile variant derive the three outlines from one definition and verify intermediate stations.
6. Derive arm lengths, upper-arm rotation and attachment locations from the generated blade and hub geometry. A fixed 90-degree rotation is valid only for the current relationship.
7. Pattern blades and appropriate supports at `360/N`; handle the central shaft/hubs separately according to the intended union of solids. Check solid counts and internal overlaps rather than copying a selection list blindly.
8. Validate one reconstruction against the intended reference, then perturb each independent parameter to check that its dependants update correctly before a dataset run.

## Validation status and limits

The current baseline blade surface extraction is already verified against a fresh rebuilt native export: all six blade NURBS surface entities match exactly. That is strong evidence for the reference geometry, not evidence that a new reduced-parameter generator exists or has passed validation.

This audit closes the profile-support-plane, loft-centreline, upper-arm-placement and circular-pattern-scope questions. Remaining native details include every sketch relation, the 98 mm dimension reference endpoints, exact guide/profile intersection constraints, numerical loft connector correspondence and full support-feature dependencies. These can be reconstructed explicitly in a clean generator, but should not be represented as already extracted.

No optimisation dataset should be generated until the chosen master-profile baseline, profile-placement rule and attachment logic pass the reconstruction and parameter-perturbation checks.
