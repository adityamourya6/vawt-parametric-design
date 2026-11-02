# Native helical VAWT geometry extraction

Correction, 2 November 2026: direct reinspection confirms helix diameter 255 mm (radius 127.5 mm), not the previously transcribed 250 mm. All three sharp-corner anchors independently confirm this. Surface coefficients and geometric reproduction checks are unchanged. See `output/profile_placement/README.md` from the project root for recovered placement equations.

Source: the verified SOLIDWORKS rotor, base and assembly in `output/verified_assembly/`.
Date: 1 November 2026. Lengths below are millimetres; angles are degrees unless stated otherwise.

## Result and scope

The current rotor and base geometry have been exported from native CAD as IGES analytic/spline surfaces. Their curves, control points, weights, knots, surface relationships and assembly instance transforms are saved as machine-readable data. This bypasses the unavailable bulk COM connection without measuring STL triangles.

The blade baseline is now numerically represented by its actual CAD spline surfaces. A new optimizer-controlled generator has **not** yet been implemented. This extraction is a geometric description, not a complete export of every original SOLIDWORKS sketch constraint or driving dimension. Some dimensions below are derived from the exported shape rather than named CAD dimensions.

## Main dimensions

| Quantity | Extracted value | Basis |
|---|---:|---|
| Rotor axis | Global Y in part coordinates | Exported surfaces and coaxial analytic geometry |
| Blade axial span | 410.000 | All three blade surfaces run from Y=0 to Y=410 |
| Number of blades | 3 | Three matching pairs of long-span side surfaces |
| Blade angular spacing | 120 | Matching geometry rotated about the shaft |
| Construction helix diameter | 255.000 | Native Helix/Spiral1 UI callout, rechecked 2 November |
| Construction helix height | 410.000 | Native feature UI |
| Construction helix pitch | 1200.000 per revolution | Native feature UI, constant pitch |
| Construction helix start angle | 15.000 | Native feature UI |
| Construction helix sweep magnitude | 123.000 | 360 × 410/1200 |
| Construction helix direction | Clockwise, reverse direction enabled | Native feature UI; frame/sign must be respected |
| Helix taper | Off | Native feature UI |
| Complete rotating envelope radius | Approximately 137.95373 | Numerical maximization over six blade side surfaces; supports and shaft lie inside this radius |
| Complete rotating envelope diameter | Approximately 275.90746 | Twice envelope radius; distinct from current-pose bounding-box width |
| Current rotor-part axial range | -150.000 to 410.000 | Exported geometry |
| Current rotor-part axial extent | 560.000 | Includes lower shaft extension; 410 is not total shaft extent |
| Main shaft outer diameter | 30.000 | Analytic cylindrical surface generators |
| Main tube inner diameter away from hub regions | 15.000 | Analytic cylindrical surface generators |
| Lower extension inner diameter | 20.000 | Y=-150 to 0; this is the bore, not outside diameter |
| Hub outer diameter | 45.000 | Analytic cylindrical surfaces |
| Lower hub axial range | 47.000 to 65.000 | Height 18.000 |
| Upper hub axial range | 347.000 to 365.000 | Height 18.000 |
| Small coaxial cylindrical feature diameter in hub ranges | 6.500 | Geometric feature; do not assign a bearing/fastener function without design confirmation |
| Support arms | 6, at two axial levels | Exported face groups |
| Lower support-arm axial bounds | Approximately 55.86075 to 63.86172 | Sampled boundary bounds; axial extent about 8.00097 |
| Upper support-arm axial bounds | Approximately 355.86075 to 363.86172 | Sampled boundary bounds; axial extent about 8.00097 |
| Separation of corresponding arm levels | 300.000 | Difference between matching boundary coordinates |
| Base plate diameter | 180.000 | Analytic surfaces |
| Base plate thickness | 15.000 | Y=0 to 15 in base-part coordinates |
| Base boss outer diameter | 60.000 | Y=15 to 45 |
| Base boss height above plate | 30.000 | Total base height 45.000 |
| Base through-bore diameter | 30.000 | Y=0 to 45 |

The cylindrical records in `component_dimensions.json` preserve each axis and generator location, including interior features. Some underlying surfaces are split into multiple trimmed faces; repeated cylinder definitions are **not** evidence of duplicate solid bodies.

## Blade loft and nonlinear geometry

Direct native UI inspection of Loft2 confirmed:

- Ordered profile list: Sketch4, Sketch7, Sketch9.
- Guide curve: Helix/Spiral1.
- Start and end constraints: None.
- Guide influence: To Next Guide.
- Merge tangent faces: enabled. Close loft and Merge result: disabled.
- No values were accepted or edited; PropertyManagers were cancelled.

Each blade has two exported bicubic side patches (degree 3 in both parameters), with control grids of 37×13 and 135×13. The source definitions, knots, weights, control coordinates and parameter domains are decoded in `blade_nurbs_baseline.json`.

The geometric surface is already an equation:

S(u,v) = [sum_i sum_j N_i,3(u) M_j,3(v) w_ij P_ij] / [sum_i sum_j N_i,3(u) M_j,3(v) w_ij].

This representation preserves the nonlinear CAD shape without inventing an ODE. RK4 would require a separate differential equation and initial conditions; it is not needed to recover these static surfaces. We should use the exact extracted representation as the baseline against which any smaller parameterization is checked.

## Spanwise section data and definitions

Follow-up verification is in `SECTION_SHAPE_VERIFICATION.md`. It includes local-span-normal surface intersections, chord-normalized shape comparisons and proper upper-to-lower thickness measurements. Those results distinguish actual section variation under the tested frames from simple rotation/scale changes. Do not treat the older normal-extent column below as maximum airfoil thickness.

`blade_sections_101_stations.csv` contains **303 rows: 101 stations for each of three blades**. Axial stations are spaced 4.1 mm apart. Full point profiles at 11 stations per blade are in `blade_profile_coordinates.json`; arbitrary additional stations can be evaluated from the exact surface definitions.

Each section is perpendicular to the **rotor axis Y**, not to the local tangent of the helical blade. The two side patches join at two reproducible points. Their connecting line defines a **geometric chord proxy**, used to record section orientation and a midpoint reference line. Leading/trailing edges and aerodynamic pitch have not been independently identified. These conventions are therefore not automatically valid aerodynamic input definitions.

For blade 1, sampled across the height:

| Geometric measurement | Range/value |
|---|---:|
| Join-to-join chord proxy | 82.80558 to 101.05570 |
| Extent normal to this chord proxy | 13.61534 to 31.55276 |
| Chord-midpoint radius | 115.24715 to 122.35151 |
| Pitch proxy relative to local tangent, modulo 180° | -3.23884 to +3.27961 |
| Midpoint-reference angular change bottom to top | -122.65711° in atan2(Z,X) convention |

The last value does not contradict the guide's 123° sweep: it measures a different reference line. The profile shapes also vary along the span. A parameter-correspondence rigid fit to the bottom section has up to 20.51 mm point residual. This is descriptive evidence that the horizontal sections are not merely one rigid profile rotated along the height; it is not proof of a defective blade or a point-to-surface fitting error.

Do not assign a NACA designation, thickness ratio or definitive solidity from the proxy values. First agree the airfoil section/frame convention and confirm the intended profiles before producing model polars.

## Assembly placement

The assembly export contains two named instances: 69 trimmed rotor faces and 9 trimmed base faces. Full 3×3 rotations and translations are in `assembly_placement.json`.

Relative to the base-part origin:

- Rotor/blade origin is 195.000 mm higher along Y.
- Blade bottom is 150.000 mm above the boss top.
- Lowest shaft end is at Y=45.000, the same axial level as the boss top.
- Blade top is at Y=605.000, giving 605.000 mm total assembly height.
- The rotor's exported azimuth is 23.59782° about Y; this is a free assembly position, not blade pitch.

SOLIDWORKS automatically rebuilt the assembly in memory when opening it. The native assembly was not saved. These transforms describe the exported, rebuilt in-memory pose. The previously documented fixed-base/free-rotor mates remain a separate kinematic specification.

## Verification and limits

- Source IGES declares millimetres; model and surface parameter coordinates are kept separate.
- All 69 rotor and 9 base trimmed-face boundary records were decoded.
- Six blade side surfaces were sampled at 101 span stations each.
- Section Y spread is below 6e-13 mm in numerical evaluation.
- At 78 checked boundary points across the six blade patches, maximum boundary-to-surface residual is 0.00058523 mm. This is an internal exported-geometry consistency check, not a manufacturing tolerance or comparison to physical measurements.
- Rotated blade-copy point comparisons agree within 1e-9 mm on the sampled grids; the 120° spacing and numerical consistency checks pass.
- Envelope maxima were refined numerically from a surface grid. They are reported as numerical estimates, not certified global extrema.
- CAD files were not saved by the extraction. The final hashes match fingerprints collected during this extraction; file timestamps remain from 31 October.
- No new interference-volume, minimum-clearance or structural analysis was performed. Earlier overlap findings remain open design checks.

## What remains before the parametric generator

1. Define the aerodynamic section frame and leading/trailing-edge convention; then derive the final chord, pitch and solidity fields.
2. Choose the fixed-envelope interpretation. The 125 mm construction radius is **smaller** than the actual 137.95 mm outer envelope radius. Using 125 mm as the allowed outer radius would reject the existing baseline.
3. Decide how supports attach when blade count and blade shape change, using the retained exact arm boundaries as reference.
4. Implement the small parameter set as controlled changes to this baseline and regenerate solids.
5. Compare regenerated baseline surfaces and solids with this extraction, and recheck intersections and envelope limits.

A complete named feature-history/constraint export is still unavailable through COM. The numerical geometry and assembly placement needed for baseline reconstruction are retained; do not interpret that as every original sketch dimension being read.

## Files and reproduction

- `rotor_exact.igs`, `base_exact.igs`, `assembly_exact.igs`: source geometric exports.
- `blade_nurbs_baseline.json`: named exact blade surface definitions and inspected loft settings.
- `rotor_iges_entities.json`, `base_iges_entities.json`, `assembly_iges_entities.json`: full decoded entity records.
- `blade_sections_101_stations.csv`: measured span fields.
- `blade_profile_coordinates.json`: section point coordinates and local proxy frames.
- `component_dimensions.json`, `support_arm_measurements.json`, `assembly_placement.json`: component geometry and placement.
- `extraction_validation.json`: numerical consistency and envelope results.
- `blade_section_profiles.png`, `blade_span_measurements.png`: inspection figures.

From the project root, after geometric exports exist:

    python tools/analyze_iges_baseline.py
    python tools/measure_helical_sections.py
    python tools/measure_baseline_components.py
    python tools/verify_helical_extraction.py
    python tools/finalize_helical_extraction.py

Format references: [SOLIDWORKS IGES entity types](https://help.solidworks.com/2022/English/EnterprisePDM/Admin/c_IGES_entity_types.htm), [STEP Tools rational B-spline surface schema](https://downloads.steptools.com/docs/igeslib/html/t_rational_bspline_surface_entity.html), and [SOLIDWORKS helix feature API](https://help.solidworks.com/2021/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IHelixFeatureData_members.html).
