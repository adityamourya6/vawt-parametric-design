# Source sketches and blade spline verification

Verified 2 November 2026. This note updates the interpretation of the earlier section and thickness reports.

## Findings

1. Loft2 uses Sketch4, Sketch7 and Sketch9 with Helix/Spiral1 as a guide, as recorded during native feature inspection.
2. All three sketches display a 98 mm dimension and R100/R170 arcs. However, direct native DXF exports contain different arc spans and arc-centre spacing. These are invariant under translation and rotation, so the three exported outlines cannot be exactly identical copies.
3. A fresh IGES export of the fully rebuilt verification copy reproduces all six previously extracted blade NURBS surface entities exactly. The extraction is consistent with the current rebuilt CAD blade geometry.
4. This verifies geometric reproduction. It does not establish that the existing loft is the intended constant-profile aerodynamic design.

## Direct profile measurements

Each export contains two profile arcs and one spline; construction and shaft circles were excluded. Profiles were sampled in their own sketch planes. No uniform scaling was allowed in the rigid outline comparison.

| Quantity | Sketch4 | Sketch7 | Sketch9 |
|---|---:|---:|---:|
| Large arc radius, mm | 170 | 170 | 170 |
| Small arc radius, mm | 100 | 100 | 100 |
| R170 arc span, degrees | 30.48095 | 29.91491 | 31.36861 |
| R100 arc span, degrees | 58.80353 | 41.40644 | 60.77093 |
| Arc-centre spacing, mm | 85.79743 | 83.67391 | 86.87544 |
| Sharp corner to farthest outline point, mm | 100.83115 | 97.97932 | 102.73017 |

The last row is a geometric measurement; it is not a reinterpretation of the displayed 98 mm sketch dimension. That dimension's reference points have not been independently decoded.

After rigid iterative closest-point alignment to Sketch4, sampled symmetric nearest-outline RMS differences were 1.13677 mm for Sketch7 and 0.51988 mm for Sketch9. These are numerical alignment results, not proofs of the globally smallest possible alignment error. Different arc spans and centre spacing already establish non-identity independently of the alignment algorithm.

See `source_sketch_profile_comparison.png`, `source_sketch_comparison.json` and the three DXF files for reproducible evidence. The plot aligns sharp-corner/farthest-point frames without changing scale.

## What was verified about the extracted spline

The verification copy was taken from the current `vawt_verified.SLDPRT`, exited from its saved Sketch9 editing state without accepting sketch edits, rolled to the end, and rebuilt to 10 solid bodies. It was exported as `rotor_recheck.igs`.

The original and fresh IGES exports each contain 1,075 parsed entities. All six blade surface entities (63, 101, 751, 789, 887 and 925) have identical parsed fields, including the entire NURBS parameter arrays and transformation references. This checks the full surface definitions rather than only a few visual samples. See `rebuilt_rotor_verification.json`.

The native source file's byte fingerprint differs from the fingerprint recorded during the original extraction. The fresh export comparison resolves the resulting blade-geometry uncertainty: the rebuilt blade surface definitions match. It does not assert that every native feature or other component is unchanged. Of all parsed IGES entities, 1,042 match exactly; the other entities have not been independently audited here.

The earlier exported-boundary check had a maximum surface residual of 0.0005853 mm. It is a complementary numerical consistency check, not a replacement for the fresh-export comparison.

## Correction to the earlier interpretation

The every-5-percent thickness numbers describe cuts through the finished loft, using the explicitly documented section planes. A section normal to the chosen midpoint curve is not necessarily normal to the CAD guide, and is not a native loft input sketch. Those measurements must not be presented as evidence that the designer deliberately specified a varying airfoil or a spanwise thickness law.

Matching radii alone do not fully constrain a profile: endpoints, arc spans, relative centres and the joining spline also matter. The source sketches were observed as underdefined. This makes unintended differences plausible, but their cause has not been established.

The earlier cubic thickness fit is descriptive only. Do not use it as a design rule or add its coefficients as independent optimisation parameters.

## Parametric modelling decision

For exact reproduction of the existing baseline, retain the three distinct source profiles, their placements, the guide and the loft surface definition. A single unchanged profile swept along a curve is not established as an equivalent construction.

For the intended design with one constant teardrop, define one master profile and derive every section from it by explicit rigid rotation and translation. Specify which frame carries the profile (horizontal section, guide-normal section or another chosen frame), section correspondence and total twist. Rebuild this as a separate design variant, then compare it with the original baseline before evaluating performance.

Circular arcs and the exported joining B-spline can be evaluated directly. RK4 is not required to recover either curve. Integration would only be justified if a differential equation were deliberately introduced to define the geometry.

## Reproduce

Run from the project root:

```
python tools/compare_source_sketch_profiles.py
python tools/verify_rebuilt_rotor_export.py
```

Both commands preserve the CAD sources and consume the saved neutral exports.
