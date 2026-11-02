> Interpretation update (2 November 2026): These measurements describe cuts through the finished loft. They do not establish intentional variation of the input airfoil sketches. Direct sketch comparison and fresh-export verification are recorded in [SOURCE_PROFILE_VERIFICATION.md](source_sketches/SOURCE_PROFILE_VERIFICATION.md). Do not use the fitted thickness curve as a parametric design law.

# Verification: does the teardrop section change along the blade?

**Finding:** yes, in both tested section conventions. The exported CAD surfaces do not produce identical section outlines under translation, rotation and uniform scaling. The local-normal sections also have different maximum upper-to-lower thicknesses.

This concerns full section thickness, not skin/wall thickness. It does not identify an airfoil family or establish that the intended CAD is faulty.

## Verification method

1. Evaluate the two side patches directly from `rotor_exact.igs`.
2. Intersect them with planes perpendicular to the shaft, then with planes perpendicular to a local span reference curve.
3. Define that reference curve as the midpoint of the two side-patch joins at each height. This is an explicit geometric convention, not an independently identified design pitch axis.
4. Form closed section loops. The plane roots are solved using [SciPy's bracketed Brent method](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.brentq.html).
5. Use the sharp seam as a trailing-edge proxy and the farthest boundary point as a nose proxy. The connecting line defines a geometric chord; it is different from the previous join-to-join proxy.
6. Measure thickness as the largest upper-minus-lower gap at a common chordwise coordinate, not the full bounding-box width or the camber-plus-thickness envelope.
7. Normalize section coordinates by chord and compare the outlines. Also compare equal-arc-length boundaries after fitting translation, proper rotation and uniform scale; this avoids relying on matching NURBS parameter indices.

## Local-normal sections

| Reference height | Chord proxy (mm) | Maximum section thickness (mm) | Thickness/chord |
|---|---:|---:|---:|
| 25% / 102.5 mm | 81.234 | 22.079 | 27.18% |
| 50% / 205.0 mm | 83.457 | 15.088 | 18.08% |
| 75% / 307.5 mm | 77.424 | 6.874 | 8.88% |

Reference height denotes where the plane passes through the reference curve. Points elsewhere on the same tilted section have different Y coordinates.

After similarity alignment to the 50% section, symmetric nearest-boundary RMS differences are about 2.32 mm at 25% and 3.19 mm at 75%, in the reference section's scale. These are geometric differences, not a CAD approximation-error tolerance.

## Shaft-normal sections

At 0%, 25%, 50%, 75% and 100%, maximum thicknesses are approximately 17.84, 22.25, 13.95, 6.52 and 16.55 mm, respectively. Their geometric thickness/chord ratios are 17.33%, 23.23%, 14.24%, 7.25% and 16.37%. Shape variation persists after normalization.

## Numerical checks and interpretation

For the primary samples, maximum plane residual is below 2.5e-11 mm and loop closure gap below 6e-14 mm. These establish numerical intersection consistency, not physical CAD accuracy. A doubled boundary sampling check is saved separately in `section_sampling_check.json`.

Doubling the boundary sampling changed chord by less than 0.019 mm and maximum thickness by less than 0.009 mm at the three local-normal sections. The verified thicknesses with doubled sampling are 22.07063, 15.08846 and 6.87355 mm; the shape-variation conclusion is unchanged. Values should be reported at sensible precision rather than as exact aerodynamic section dimensions.

The local-normal check rules out the simple explanation that **only** horizontal slicing causes the observed differences under the tested reference frame. It does not prove that no other sweep-frame convention could represent the original construction. Exact reconstruction should retain the extracted loft surfaces/profiles; a constant-profile sweep would need a geometric comparison before being accepted as equivalent.

Files:

- `verified_normalized_section_comparison.png`: normalized profiles in both plane conventions.
- `verified_section_shape_variation.csv` and `.json`: measurements and comparison metrics.
- `section_sampling_check.json`: doubled-sampling measurements.
- `tools/verify_section_shape_variation.py`: reproducible verification code.

Earlier `normal_extent_mm` values in the extraction table measure full profile extent normal to a join chord. They are **not** the same quantity as maximum upper-to-lower section thickness reported here.
