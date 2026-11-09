# C03 and default-input surface recovery

## Verified result

The same **tangency-preserving direct-surface pipeline** successfully regenerates both the default inputs and C03. A fresh paired run from empty output folders passes native rebuild, single-solid/zero-fault checks, the unchanged finished-body position and normal targets, smooth native joins, independent bidirectional surface comparisons and the fixed radial constraint. No tolerance was loosened to obtain this result.

The earlier nine-section automatic loft is retained as a failed construction approach. Correcting section tangency alone did not resolve its finished-surface errors; explicit surface construction did.

## Saved native models

- [Default-input model](../../native_loft_reconstruction/g1repeat1109base/g1repeat1109base.SLDPRT)
- [C03 model](../../native_loft_reconstruction/g1repeat1109c03/g1repeat1109c03.SLDPRT)
- [Machine-readable paired verification](verification.json)
- [Historical baseline regenerated separately](../../native_loft_reconstruction/legacyg11109base/reconstructed_blade.SLDPRT)
- [Historical baseline reproduction comparison](../../native_loft_reconstruction/legacyg11109base/comparison.json)

The uniquely named native files can be opened together without SolidWorks' same-filename conflict.

## What changed

```mermaid
flowchart LR
 A[Frozen six-parameter design] --> B[Preserved three source profiles]
 B --> C[Scale and thickness deformation]
 C --> D[Align corresponding curve directions]
 D --> E[Interpolate dependent section coefficients]
 E --> F[Enforce arc / spline tangent directions]
 F --> G[Place sections using radius and twist equations]
 G --> H[Fit six explicit rational surface patches]
 H --> I[Close caps and sew a valid solid]
 I --> J[Import STEP into a native SolidWorks part]
 J --> K[Native validity + shape + joins + envelope]
 K --> L[Paired verification: default and C03]
```

### Tangency correction

The old coefficient blend preserved endpoints but not parallel tangents. For each joining-spline end, let E be its endpoint, C its adjacent control point, and t the corresponding unit arc tangent. Set

$$C_{new}=E+\|C-E\|\,\sigma t,$$

where sigma chooses the direction consistent with the original handle. Endpoints and handle length are retained. At the original three profiles, this leaves the source curve unchanged within numerical precision because its handles already align. Between reference planes, it explicitly enforces G1 side-join tangency. The intentionally sharp guide corner and blade end-cap edges remain excluded from smooth-join requirements.

The full section placement law remains

$$P(s,u)=G(s)+q_r(s,u)e_r(s)+q_t(s,u)e_t(s),$$

$$\theta(s)=75+\Phi[1-s-a s(1-s)],\qquad G(s)=(R\cos\theta,Hs,R\sin\theta).$$

### Direct surface construction

The automatic loft still deviated from this corrected shape for both cases (maximum sampled skin errors approximately 0.593 mm for default inputs and 0.779 mm for C03). Therefore the successful path builds the surfaces rather than asking that loft to infer them.

The three corresponding rational segment families define three patches in each half-height interval, for six side patches total. Homogeneous world-space coefficients are interpolated with degree-seven height splines, retaining the cubic profile basis. Adaptive height-node refinement checks 1,001 heights per patch against a 1e-8 mm pole-position target; actual fitted errors are at most about 4.14e-9 mm across these two cases. Positive weights are required.

Two exact reference-outline caps close the sides. OpenCascade validates the sewn solid before STEP export. SolidWorks then imports it and independently checks one rebuilt solid, zero native body faults, positive volume and the 410 mm height. This avoids the automatic-loft fitting discrepancy.

**Native editability:** these are imported SolidWorks solids regenerated parametrically from Python/design inputs. They are not an editable SolidWorks guided-loft feature tree. STEP, IGES, explicit surface coefficients and native part files are retained.

## Measurements from the fresh paired run

| Case | Native solids / faults | Profile gap (mm) | Guide gap (mm) | Independent forward gap (mm) | Independent reverse gap (mm) | Native smooth-join angle (deg) | Radius upper (mm) | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| base | 1 / 0 | 9.32e-11 | 3.25e-11 | 4.93e-09 | 3.49e-10 | 3.44e-09 | 134.001192093 | Pass |
| c03 | 1 / 0 | 9.83e-11 | 1.23e-11 | 1.19e-08 | 2.02e-09 | 2.81e-08 | 121.538786446 | Pass |

Finished-body position checks use 4,268 equation-derived samples per case, including heights between the nine displayed section planes. Normal comparison uses 3,069 smooth-side positions. The recorded native query returns zero for some near-surface skin distances; those values are not interpreted as exact equality. Independent off-grid projections on exported NURBS corroborate the result.

Independent checks use 33 forward and 72 reverse points per case, with distance target 1e-6 mm and normal target 0.001 degrees. Native join checks compare 63 adjacent-face normal pairs across seven smooth edges, with target 1e-4 degrees. The cap transitions and two intentionally sharp guide edges are excluded. The full-body radius is conservatively bounded from 720 native support directions against the unchanged 137.9674914715258 mm limit.

The original finished-body thresholds also remain unchanged: original-profile distance 1e-7 mm, guide distance 1e-4 mm, remaining skin distance 1e-3 mm and normal agreement 1 degree.

## The historical baseline remains reproducible

A separate fresh run of the legacy three-profile default passes its existing native/radial gates and strict source comparison: **21,594 surface samples, maximum difference approximately 1e-9 mm**. The original native reference file is unchanged.

The new default-input model uses the corrected explicit interpolation and is **not geometrically identical to that historical loft**. Its blade volume is approximately 435,354.140 mm^3, versus 399,257.470 mm^3 historically (approximately +9.04%). Neither the preserved reference nor the legacy default path has been overwritten or silently redefined. The new result demonstrates that the same new construction works for default parameters and C03.

## Reproduction

Tested with Windows Python 3.14, SolidWorks 2024 SP1, and the pinned optional backend requirements:

```powershell
python -m pip install -r requirements-direct-surface.txt
python tools/run_smooth_surface_study.py --batch freshpair --prefix freshg1 --cases base c03
```

Use fresh alphanumeric run identifiers. Existing generated STEP files, native outputs and completed checks are preserved. The command constructs, imports, evaluates, checks native joins, independently checks the exported surfaces and emits a joint verdict. Native operations run serially; prior CAD automation settings are restored. Evaluation uses uniquely named inspection copies to avoid conflicts with user-open models.

The preserved legacy reproduction can be repeated with a fresh name:

```powershell
python tools/check_legacy_regeneration.py --run freshlegacy
python tools/screen_helical_envelope.py freshlegacy --min-refinements 4
python tools/compare_native_loft.py freshlegacy
python tools/verify_helical_candidate.py freshlegacy
```

## Scope and excluded probe

This resolves the demonstrated smooth-section and finished-surface problems for the **tested default/C03 single-blade pair**, with an independent fresh repeat. It does not certify the full parameter domain, all other sampled designs, regenerated rotors/support joints, CFD, structural strength or physical performance. G1 tangency is tested; global curvature continuity and a formal global Hausdorff bound are not claimed.

An initial native join diagnostic incorrectly used edge parameter ranges on underlying curves whose domains had been shifted during import. It extrapolated some points beyond Y=410 mm and is excluded. `native_join_checks_v2.json` uses the actual curve domain, verifies its endpoints against the native edge endpoints, rejects out-of-height samples, and is authoritative. The excluded initial JSON is retained for auditability.

Implementation: [section law](../../../helical_smooth_sections.py), [explicit surface builder](../../../helical_direct_surface.py), [one-command study](../../../tools/run_smooth_surface_study.py). Completed measurement logs are in this folder; initial native-loft and direct-surface attempts remain under the archived study/native output folders.
