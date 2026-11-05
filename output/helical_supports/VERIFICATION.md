# Dependent supports and sampled joint coverage

The `supported3native` experiment combines the accepted `count3final` blades
with the recovered central shaft/hubs and six newly trimmed elliptical arms.
This changes support geometry on the experimental branch; it does not replace
the accepted original CAD baseline.

Recovered Sketch18 inputs are in `referenceaudit/section.json` with source
fingerprints and extraction method in `referenceaudit/provenance.json`.
The original part is stored in a rolled-back state; only a separate inspection
copy is rolled forward and rebuilt. Recomputed source features are not claimed
to reproduce the frozen full-rotor export exactly. The original file is unchanged.

The native section is 30 by 8 mm, with tangential offset 3.349509482 mm and arm
heights 59.861230846 and 359.861230846 mm. Its radial extrusion direction is
offset -20.041630746 degrees from the baseline guide at each station. The
nonlinear candidate therefore needs headings 155.941775501 and 68.345111980
degrees for its first lower/upper arm pair: separation 87.596663521 degrees,
rather than the original fixed 90-degree copy. Other pairs add 120/240 degrees.

Each elliptical blank is cut against the central body and the actual target
blade. The generator retains the hub-connected component, excluding the small
coaxial-bore remnant and the outboard remainder. Final arm bodies are static
native imports and must be regenerated after any design change.

Verified native results:

- Rebuild passes; 10 solid bodies, all with zero native faults.
- All 45 body pairs have no positive-volume Boolean intersection.
- All 12 intended arm contacts have minimum distance below 2.2e-11 mm.
- Each of those 12 contacts temporarily unites into one zero-fault solid.
- Arm radial upper bounds are 121.371096 mm lower and 120.744696 mm upper,
  from native extreme points in orthogonal arm-frame directions plus a 1e-6 mm
  guard. Central geometry lies inside its own orthogonal projection enclosure.
- Combined conservative radius remains 137.160436854 mm, leaving
  0.807054618 mm clearance to fixed R_max 137.967491472 mm.

Underlying APIs follow the official
[elliptical extrusion example](https://help.solidworks.com/2025/English/api/sldworksapi/Create_Temporary_Elliptical_Extrusion_Example_VB.htm).
`supported3native/validation.json` records source/output fingerprints and
per-arm contact, union and enclosure evidence. Native deliverables are
`rotor_supported.SLDPRT` and `rotor_supported.igs`.

This verifies native solid validity, trim contacts, nonpenetration and radial
enclosure for this one three-blade candidate. It does not establish structural
bonding, manufacturing tolerances, complete original-support reproduction,
CFD suitability or performance. Supported two/four-blade results and sampled interface coverage are recorded
below. CFD preparation remains a subsequent step.


## Supported blade-count variants

| Run | Blades | Arms | Solid bodies | Tested body pairs | Intended contacts | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| supported2native | 2 | 4 | 7 | 21 | 8 | Pass |
| supported3native | 3 | 6 | 10 | 45 | 12 | Pass |
| supported4verified | 4 | 8 | 13 | 78 | 16 | Pass |

All three rebuild as zero-fault solids with no positive-volume body
intersections. Every intended arm contact has minimum distance below 2.3e-11 mm
and forms one zero-fault temporary union solid. Conservative radial clearance
is 0.807054618 mm in all three cases. Corresponding validation reports contain
source/output fingerprints and per-arm evidence. These trials cover the same
combined continuous parameters at three discrete blade counts, not the full
approved parameter domain. Joint coverage assessment is recorded separately below.


## Sampled joint coverage

Run `python tools/check_support_coverage.py <supportedRun>` after the native
support gate passes. New `coverage.json`, `coverage_samples.csv` and
`coverage_meshes.npz` files preserve the separate assessment and its evidence.

| Blades | Interfaces | Contact samples | Fine projected coverage | Maximum refinement change | Result |
| --- | ---: | ---: | --- | ---: | --- |
| 2 | 8 | 808 | 99.9957-99.9973% | 0.016569% | Pass |
| 3 | 12 | 1,212 | 99.9957-99.9973% | 0.016569% | Pass |
| 4 | 16 | 1,616 | 99.9957-99.9973% | 0.016569% | Pass |

Each arm has one cylindrical hub end, one spline blade end and an extruded
elliptical side. Unsupported face topologies are rejected for explicit
classification. Native meshes at chord/plane tolerances 0.005 and 0.001 mm,
with maximum facet widths 3 and 1.5 mm, are projected onto the plane normal to
the arm axis. Their areas are compared with pi*15*4 = 188.495559215 mm2.
A curved end has greater actual surface area than its planar footprint, so
actual end-face area is not used as a coverage fraction.

Acceptance requires fine projected-area relative error <=0.001, refinement
change relative to the full ellipse <=0.001, and maximum native contact sample
gap <=0.0001 mm. For each interface, 101 fine-mesh triangle centroids are
projected onto the native trimmed arm-end face and compared with native
trimmed faces on its intended blade or hub. All 3,636 samples pass, with maximum
recorded residual below 8e-15 mm. These residuals describe native numerical
self-consistency; they are not physical or manufacturing accuracy.

The fractions slightly below 100% are mesh estimates of the curved boundary,
not measurements of missing material. Finite sampling and integrated projected
area do not prove exact continuous coverage or rule out arbitrarily small
local defects. Structural bonding, materials, tolerances, CFD volume/mesh
quality and performance remain unverified.

Read-only macros perform bulk extraction inside SOLIDWORKS; all three saved
parts retain their original fingerprints. The [native area API](https://help.solidworks.com/2026/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IFace2~GetArea.html)
reports approximate areas, so its numbers are retained only as diagnostics.
Mesh extraction uses the documented [tessellation API](https://help.solidworks.com/2025/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IBody2~GetTessellation.html)
and face-facet maps. All 37 automated helical tests pass, including independent
recomputation of the archived projected areas, contact gates and fingerprints,
and rejection checks for deliberately partial coverage and gapped contacts.
