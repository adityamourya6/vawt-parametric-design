# Dependent support trial: three-blade nonlinear rotor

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
CFD suitability or performance. Interface coverage assessment and any CFD preparation remain subsequent checks;
supported two/four-blade results are recorded below.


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
approved parameter domain. Joint coverage assessment is separate.
