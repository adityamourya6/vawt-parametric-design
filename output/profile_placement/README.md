# Dependent placement of the three original profiles

This step recovers the guide-attached point and an explicit placement convention for the original three sketch outlines. It creates profile curves and examples, not a lofted blade solid.

## Verified correction

The guide diameter is **255 mm**, giving radius **127.5 mm**. The earlier 250 mm / 125 mm entries were a transcription error. Native Helix/Spiral1 was reopened on 2 November 2026: height 410 mm, pitch 1200 mm, start angle 15 degrees, clockwise, reverse direction on, diameter callout 255 mm. No feature edits were accepted.

Independently, the common sharp endpoint of the R100 and R170 arcs in all three DXF sketch exports has radius 127.5 mm. Its measured global angles match:

| Profile | Height fraction s | Height Y, mm | Angle atan2(Z,X), degrees |
|---|---:|---:|---:|
| Sketch9 | 0 | 0 | 198 |
| Sketch7 | 0.5 | 205 | 136.5 |
| Sketch4 | 1 | 410 | 75 |

Thus the **sharp corner follows the helix**, rather than the profile centre or rounded end. This is geometric evidence; it does not decode the original native Pierce/Coincident relation records.

## Equations

The rotor axis is global Y. Use horizontal profile planes and positive angle theta = atan2(Z,X). Fix the upper guide phase theta_top. Define H as height, R as guide radius, T as total twist in degrees, and s in [0,1]:

```
theta(s) = theta_top + T*(1-s)
G(s) = [R*cos(theta), H*s, R*sin(theta)]
e_r = [cos(theta), 0, sin(theta)]
e_t = [-sin(theta), 0, cos(theta)]
P(s) = G(s) + q_r*e_r + q_t*e_t
```

Trigonometric evaluation uses radians. q_r and q_t are profile-local coordinates measured from the sharp corner in radial and azimuthal tangent directions. An optional additional profile rotation beta acts on this two-dimensional coordinate pair around its sharp-corner anchor before placement. The baseline uses beta=0.

Holding upper phase fixed is the explicitly chosen variation convention. The baseline upper phase 75 degrees matches the native 15-degree start-angle setting in this model's sketch orientation. Do not assume a universal 90-minus-start-angle conversion for unrelated models or arbitrary reference planes.

For nonzero total twist magnitude, pitch magnitude follows `P = 360*H/abs(T)`. A negative T reverses the angular progression; T=0 is a straight, untwisted guide with no finite helix pitch. The sign must be carried explicitly. Relative guide angle between arms separated by height d has magnitude `abs(T)*d/H`; the actual arm attachment still requires evaluation on the generated blade.

Each original outline is retained separately as two circular arcs and a rational B-spline. The sample construction uses those three outlines; it does not silently replace them with a constant teardrop.

## Files and use

- `profiles_local.json`: analytic profile coefficients, recovered anchor convention and source fingerprints.
- `placed_profiles.json`: placed contour samples for the baseline and illustrative 90/150-degree twist examples. These are examples of relationships, not proposed optimisation bounds or validated turbine designs.
- `placement_examples.png`: common-axis visual comparison of the three placements.
- `validation.json`: source-anchor, curve round-trip and rigid-shape checks.

Run `python profile_placement.py` from the project root to regenerate these files. Programmatic placement:

```python
from profile_placement import BASELINE, extract_profiles, contour, place
profiles, checks = extract_profiles()
settings = dict(BASELINE, total_twist_deg=90, guide_radius_mm=150)
profile = profiles[1]
points_xyz = place(contour(profile), profile['height_fraction'], settings)
```

The guide-anchor errors for the three original exports are below 7e-11 mm. Analytic local-coordinate conversion and replacement reproduce those DXF curves to the same numerical tolerance. Rigid shape-distance checks remain below 3e-14 mm for twist examples; separate checks also cover height, radius and beta changes.

The native blade's sharp-edge NURBS approximation differs from the ideal analytical helix by at most approximately 0.00691 mm across 1,001 tested points. This is a sampled discrepancy, not a rigorous global bound or a new blade reconstruction error.

## Remaining precision questions

The 98 mm dimension was directly selected: its identifier is `D2@Sketch4`, primary value 98 mm, displayed text `<DIM>`. Its exact native geometry attachment references remain undecoded. It is not established as aerodynamic chord and is not used as the chord control here.

The local-coordinate round-trip verifies the saved DXF sketches, not their full equivalence to every curve of the final CAD loft. A separate dense-sampling screen finds source-profile-to-finished-loft-section discrepancies of roughly 0.41 mm at the top, 0.23 mm at the middle and 0.26 mm at the bottom. These are sampled nearest-distance results, not exact global bounds. Their cause is unresolved. We must not claim that these DXF profile definitions alone already reproduce the final CAD surface; anchor recovery and full contour fidelity are separate checks.

Loft connector settings and numerical reproduction of the three-profile solid are still subsequent work. No solid validity, intersections, CFD suitability or performance improvement is claimed for these example placements.
# Native spline update, 2 November 2026

Joining spline coefficients now come directly from SolidWorks, validated against 201 native evaluations per profile to less than 8.3e-13 mm. Circular arcs retain their checked analytic DXF definitions. The 98 mm dimension joins the sharp guide corner to the middle spline fit point. Earlier DXF joining-spline discrepancy notes below describe the previous extraction and no longer describe the current generated profile curves. This output still contains curves only; no new loft solid has been validated. See `reports/helical_baseline/NATIVE_DEPENDENCY_FINDINGS.md` from the project root.
