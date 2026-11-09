# Direct-G1 complete supported-rotor evaluation

**10 of 10 accepted source designs complete every recorded native geometric gate.** Default and C03 were evaluated first, followed by the remaining eight accepted blades. Every model uses its frozen blade count and unchanged blade geometry, bounds and outer-radius limit.

Across the accepted supported models: **103 native solids**, **501 body-pair nonoverlap checks**, **124 intended contact interfaces** and **12524 retained contact samples**. Blade-only rotors additionally pass 35 native spacing/intersection checks. Original native and inspection references remain byte-identical.

![Native dimensions, clearance and volume comparison](comparison.png)

| Design | Blades | Solids | X x Y x Z dimensions (mm) | Min. blade spacing (mm) | Radial clearance (mm) | Volume (cm3) | Supported model |
|---|---:|---:|---|---:|---:|---:|---|
| Default | 3 | 10 | 267.344 x 560.000 x 267.087 | 130.694 | 3.966298 | 1732.134 | [Part](../../helical_supports/g1repeat1109base/supported_g1repeat1109base.SLDPRT) |
| C01 | 3 | 10 | 264.069 x 560.000 x 265.031 | 124.389 | 5.238677 | 1809.690 | [Part](../../helical_supports/g1rest1109c01/supported_g1rest1109c01.SLDPRT) |
| C02 | 4 | 13 | 252.800 x 560.000 x 252.800 | 77.184 | 11.266245 | 1833.859 | [Part](../../helical_supports/g1rest1109c02/supported_g1rest1109c02.SLDPRT) |
| C03 | 2 | 7 | 239.821 x 560.000 x 241.421 | 194.713 | 16.428704 | 987.089 | [Part](../../helical_supports/g1repeat1109c03/supported_g1repeat1109c03.SLDPRT) |
| C04 | 3 | 10 | 265.167 x 560.000 x 264.733 | 111.713 | 3.562925 | 1889.753 | [Part](../../helical_supports/g1rest1109c04/supported_g1rest1109c04.SLDPRT) |
| C05 | 3 | 10 | 246.639 x 560.000 x 250.357 | 101.091 | 11.046302 | 1841.065 | [Part](../../helical_supports/g1rest1109c05/supported_g1rest1109c05.SLDPRT) |
| C06 | 3 | 10 | 231.026 x 560.000 x 230.290 | 119.442 | 22.425532 | 1189.229 | [Part](../../helical_supports/g1rest1109c06/supported_g1rest1109c06.SLDPRT) |
| C08 | 2 | 7 | 255.318 x 560.000 x 253.242 | 186.288 | 9.997070 | 1524.838 | [Part](../../helical_supports/g1rest1109c08/supported_g1rest1109c08.SLDPRT) |
| C09 | 4 | 13 | 265.983 x 560.000 x 265.983 | 86.687 | 4.936177 | 1931.027 | [Part](../../helical_supports/g1rest1109c09/supported_g1rest1109c09.SLDPRT) |
| C10 | 4 | 13 | 269.570 x 560.000 x 269.570 | 78.274 | 2.591936 | 2094.720 | [Part](../../helical_supports/g1rest1109c10/supported_g1rest1109c10.SLDPRT) |

## What is verified

1. Each direct-G1 source blade is authorized through its native, finished-body, smooth-join, independent-surface and radius checks, with saved fingerprints. C07 cannot pass this source gate.
2. Native body copies are equally spaced around global Y according to the design's N=2/3/4 count. Surface samples verify the rigid transforms; native blade pairs have positive clearance and no solid intersections.
3. The preserved shaft/hub body is copied. Elliptical arms are regenerated at the recorded lower and upper stations, then trimmed against the hub and intended blade. Exactly one target blade and one hub-connected arm component are required.
4. Every arm has zero native contact gap within the recorded criterion, no positive-volume penetration into hub/blade, and forms a single zero-fault temporary union with each intended mating body.
5. Every final model rebuilds with the expected 1+3N solids and zero reported native faults. All body pairs are checked for unintended overlap. The conservative complete-model radial enclosure is inside the unchanged 137.9674914715258 mm limit.
6. Two native mesh refinement levels assess each arm-end projected coverage against the full ellipse. Each interface retains 101 native contact samples. Coverage and mesh-convergence thresholds remain unchanged.
7. The saved models are reopened under unique names; native solid counts, fault status, full-axis extrema and total solid volumes are measured and saved with fingerprints.

The **560 mm overall height** includes the preserved shaft extending to Y=-150 mm below the 410 mm blade span. Dimensions come from native extreme-point queries, not a padded display bounding box. Volumes sum the nonoverlapping native solids; no material density or mass is assumed.

## C07 remains excluded

C07 is a valid and accurately generated blade but exceeds the fixed envelope. Its saved blade remains in the [eleven-design blade study](../../direct_surface_studies/directg1rest1109/VERIFICATION.md). No complete supported model is created from a rejected source blade.

## Evidence and reproduction

- [Full geometric verification and artifact fingerprints](verification.json)
- [Comparison CSV](comparison.csv)
- [Initial default/C03 stage results](../g1pair1109/results.json)
- [Remaining eight stage results](../g1rest1109/results.json)
- Each linked native part has an adjacent `validation.json`, `coverage.json`, `coverage_samples.csv`, `coverage_meshes.npz`, `assembly_measurements.json` and IGES export.

Generation is serial. The source blade run names identify the rotor and supported-model folders. Use fresh output names for a new independent study, or preserve the existing generated geometry before attempting to rerun; builders intentionally refuse existing output directories.

For an independent default regeneration without overwriting archived output folders, choose a fresh run name:

```powershell
python tools/build_helical_rotor.py g1repeat1109base freshdefault
python tools/build_helical_supports.py freshdefault freshdefault
python tools/check_support_coverage.py freshdefault
python tools/measure_supported_rotors.py --runs freshdefault
```

The deliverables are **SolidWorks multibody parts**, regenerated through Python, rather than mated SLDASM assemblies or editable native loft feature trees. Support joints are regenerated to the new blade surfaces and are not claimed to reproduce the historical penetrating joints. Geometric contact and sampled coverage do not establish structural bonding, strength, manufacturing fit, CFD quality or physical performance. These ten finite cases do not certify the entire continuous parameter domain.
