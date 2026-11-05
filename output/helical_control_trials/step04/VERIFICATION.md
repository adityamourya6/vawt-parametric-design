# Independent thickness control, 4 November 2026

Implemented on `experiment/helical-design-controls`; the main-branch native
baseline and original source CAD are preserved. The new control passes local
native experiments, with explicit endpoint rejections retained below.

## Definition

For each of the three recovered input sketches, the fixed baseline chord runs
from the sharp guide anchor to the farthest boundary point. Circular-arc extrema
and stationary squared-distance roots on every rational/polynomial spline span
determine that point, rather than choosing a coarse sampled nose.

In that fixed frame the map is:

```
q_new = chord_scale * (q_chord + k_t*q_normal)
```

The guide anchor and chordwise coordinates stay fixed when only k_t changes.
Maximum upper-minus-lower gap at a common chord coordinate scales by k_t, so
input-sketch `(t/c)_new = k_t*(t/c)_baseline`. Camber relative to the chord line
also scales. This is not a camber-preserving map and does not assert the same
thickness ratio change on every interior section of the finished loft.

Circular arcs become exact positive-weight rational quadratic splines before
the affine deformation. Native spline parameters use the supported rational
dimension 4; all native curves are independently evaluated after creation.
The usual k_t=1 path retains the original native circular arcs.

API references: [rational spline dimension](https://help.solidworks.com/2024/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.ISplineParamData~Dimension.html),
[control points and weights](https://help.solidworks.com/2011/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchManager~CreateSplinesByEqnParams.html).

## Native trials and geometry gates

All cases retain height 410 mm, twist 123 degrees, section scale 1, upper phase
75 degrees and fixed R_max 137.9674914715258 mm. Non-baseline thickness trials
use guide radius 126.5 mm; baseline and identity controls use 127.5 mm.

| Run | k_t | Native result | Conservative outer radius (mm) | Final gate |
| --- | ---: | --- | ---: | --- |
| thick04base | 1 | One solid, zero reported faults | 137.967491 | Pass |
| thick04thin | 0.98 | One solid, zero reported faults | 136.863773 | Pass |
| thick04thick | 1.02 | One solid, zero reported faults | 137.355386 | Pass |
| thick04low | 0.8 | Guided loft failed after profile checks | Unavailable | Rejected |
| thick04high | 1.2 | One solid, zero reported faults | 139.676380 | Rejected: outside radius |
| thick04identity | 1, forced rational arcs | One solid, zero reported faults | 137.957406 after refinement | Pass |

For each nontrivial thickness trial, all three native curves per sketch were
checked at 101 parameters: 909 comparisons per blade. Maximum native curve
errors are around 6e-14 mm. The native loft connector landmarks follow the same
affine map and pass the existing 1e-5 mm gate for completed solids. The native
body, source profile and thickness reports are retained per run. The failed
0.8 case preserves inputs, 909-point curve checks in its log, and a typed
`create_loft` rejection, without claiming a valid solid.

The 501-point-per-curve / 501-chord-station input-profile measurement checks show
maximum chord error 1.43e-14 mm and t/c mapping error 2.50e-16 across the suite.
These are numerical mapping checks on recovered profiles, not physical
manufacturing tolerances. The source input profiles retain their different
baseline t/c values (approximately 17.33%, 14.24% and 16.37% from bottom to top).

The accepted 1.02 model was inspected in isometric view. It has approximately
0.612106 mm conservative radial clearance. `cad_cleanup.json` records closing
six idle documents, including the failed unsaved trial, and leaving only that
accepted model open and active. Saved artifacts were not deleted.

## Baseline and representation-control checks

The ordinary k_t=1 rerun passes the original strict comparison against 21,594
preserved CAD surface samples: maximum difference approximately 1e-9 mm.

The forced-rational identity control uses geometrically identical profile
curves but takes a different native loft representation path. It differs from
the reference by at most 2.25631e-5 mm (RMS 7.30179e-6 mm) over 21,594 corresponding
normalized side-patch parameter samples. It passes a separately declared
1e-4 mm numerical representation-control tolerance, not the strict baseline
tolerance. Like-for-like closed oriented meshes at resolution 401 differ in
volume by approximately 0.0038004 mm3. This is sampled verification, not a global
Hausdorff bound.

The identity control's first three-round radial bound was inconclusive by
4.89e-7 mm. A fourth knot-insertion round tightened the conservative bound to
137.95740638813078 mm, inside the unchanged R_max. Both the original inconclusive
record and the refined report/gate are retained. The radial checker now refines
inconclusive cases up to five rounds. It identifies side faces from their
full-height extent instead of assuming fixed IGES entity IDs, which changed
when arcs were exported as rational splines.

## Evidence, tests and volume-query limitation

`summary.json` records six outcomes and per-profile measurements. Thin-case
`thickness_candidate_verification.json` includes the completed thickness gate;
the earlier native/radial-only report is preserved. The identity control's
final gate is `refined_candidate_verification.json`, based on
`envelope_refined.json`. New candidates with changed k_t require three thickness
measurement records and all nine native curve sample sets. Incorrect t/c
evidence is rejected even if the body and radius are valid.

Eighteen automated tests pass, covering exact rational circles, an interior
stationary chord extremum, baseline identity, anchor/chord preservation, t/c
mapping, rational native evidence, missing/incorrect thickness evidence and the
existing candidate gates. Python compilation and whitespace checks pass.

`mass_accuracy.json` compares the retained body-volume queries with
IModelDocExtension.GetMassProperties2 at accuracy 2. Results depend on native
integration settings: for example, the baseline/identity default body queries
differ by about 873 mm3, but their maximum-accuracy queries differ by about
0.846 mm3, and the matched 401 meshes differ by only 0.0038 mm3. These query
values are not exact volume truths or aerodynamic improvements. The audit
does not alter saved geometry or invalidate the separate sampled surface checks.
See [native mass query accuracy](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDocExtension~GetMassProperties2.html).

## Scope and next work

The 0.8 and 1.2 endpoint outcomes show why the approved preliminary interval is
not a certified feasible range. This step implements and locally verifies the
input-profile thickness control. Nonlinear twist distribution, blade-count
replication, blade spacing, support interfaces, known assembly overlaps, CFD
and physical performance remain outstanding.
