# Remaining nine designs: direct-surface regeneration and verification

The nine remaining frozen designs C01, C02 and C04–C10 have all been regenerated through the same direct G1 surface pipeline used for the default/C03 pair. **8 of the nine accepted; 1 rejected.** Every one builds as a valid native single-blade solid and passes the finished-surface, smooth-join and independent exported-surface checks.

Including the previously verified default/C03 pair, **10 of eleven designs pass all recorded blade gates**. Inputs, bounds, tolerances and the fixed envelope remain unchanged. The original native reference is unchanged.

| Case | Generation | Native solids / faults | Surface fidelity | Smooth joins + independent export | Radius upper (mm) | Decision | Native model |
|---|---|---:|---|---|---:|---|---|
| base | Prior pair | 1 / 0 | Pass | Pass | 134.001192 | Accepted | [Part](../../native_loft_reconstruction/g1repeat1109base/g1repeat1109base.SLDPRT) |
| c01 | New | 1 / 0 | Pass | Pass | 132.728813 | Accepted | [Part](../../native_loft_reconstruction/g1rest1109c01/g1rest1109c01.SLDPRT) |
| c02 | New | 1 / 0 | Pass | Pass | 126.701245 | Accepted | [Part](../../native_loft_reconstruction/g1rest1109c02/g1rest1109c02.SLDPRT) |
| c03 | Prior pair | 1 / 0 | Pass | Pass | 121.538786 | Accepted | [Part](../../native_loft_reconstruction/g1repeat1109c03/g1repeat1109c03.SLDPRT) |
| c04 | New | 1 / 0 | Pass | Pass | 134.404565 | Accepted | [Part](../../native_loft_reconstruction/g1rest1109c04/g1rest1109c04.SLDPRT) |
| c05 | New | 1 / 0 | Pass | Pass | 126.921188 | Accepted | [Part](../../native_loft_reconstruction/g1rest1109c05/g1rest1109c05.SLDPRT) |
| c06 | New | 1 / 0 | Pass | Pass | 115.541959 | Accepted | [Part](../../native_loft_reconstruction/g1rest1109c06/g1rest1109c06.SLDPRT) |
| c07 | New | 1 / 0 | Pass | Pass | 140.740384 | Rejected: radial_envelope | [Part](../../native_loft_reconstruction/g1rest1109c07/g1rest1109c07.SLDPRT) |
| c08 | New | 1 / 0 | Pass | Pass | 127.970420 | Accepted | [Part](../../native_loft_reconstruction/g1rest1109c08/g1rest1109c08.SLDPRT) |
| c09 | New | 1 / 0 | Pass | Pass | 133.031314 | Accepted | [Part](../../native_loft_reconstruction/g1rest1109c09/g1rest1109c09.SLDPRT) |
| c10 | New | 1 / 0 | Pass | Pass | 135.375555 | Accepted | [Part](../../native_loft_reconstruction/g1rest1109c10/g1rest1109c10.SLDPRT) |

## Rejection details

**C07** is a valid, accurately generated solid but exceeds the fixed outer radius. Native directional support proves a radius of at least **140.739043218 mm**; the conservative upper bound is **140.740383965 mm**, versus the unchanged **137.967491472 mm** limit. Its rejection is an envelope constraint, not a generator or smoothness failure. The saved rejected native model is retained.

## Checks performed

For each newly generated model:

- Equation-defined G1 sections and six explicit rational side surfaces, with positive weights and sampled fitting target 1e-8 mm.
- Valid sewn solid before STEP export; independent SolidWorks import, native rebuild, exactly one positive-volume solid, zero reported body faults and the fixed 410 mm height.
- 4,268 intended-to-native position samples and 3,069 smooth-side normal comparisons. The numerical targets are unchanged: guide 1e-4 mm, original profiles 1e-7 mm, remaining skin 1e-3 mm and normals 1 degree. Native zero-distance returns are not interpreted as exact equality.
- 63 normal comparisons across seven native smooth edges; cap transitions and the intentional sharp guide edges are excluded. Maximum allowed mismatch remains 1e-4 degrees.
- Independent off-grid checks on exported NURBS: 33 forward and 72 reverse positions, with 1e-6 mm distance and 0.001 degree normal targets.
- Full-body conservative radial bound from 720 native support directions, compared with the fixed outer-radius limit.
- Frozen source-input and saved-artifact fingerprints.

The strict study command returns a nonzero final verdict when a case is rejected; every requested generation and verification stage completed, and the per-case results distinguish correct envelope rejection from execution failure.

## Evidence and reproduction

- [Nine-case machine-readable verification](verification.json)
- [Combined eleven-case summary](all_eleven_cases.json) and [CSV](all_eleven_cases.csv)
- [Previously verified default/C03 pair](../directg1repeat1109/VERIFICATION.md)
- Stage logs in `logs/`; detailed inputs, STEP/IGES/native parts and per-model checks are linked through each native output directory.

Repeat with fresh alphanumeric batch and prefix names:

```powershell
python tools/run_smooth_surface_study.py --batch freshnine --prefix freshnine --cases c01 c02 c04 c05 c06 c07 c08 c09 c10
```

These models regenerate from Python parameters and import into SolidWorks as solids; they do not have an editable native loft feature tree. The new interpolation is not an exact reproduction of the historical loft. That original baseline remains preserved and separately reproducible.

**Scope:** single blades at these eleven frozen input sets. New complete rotors, blade spacing, regenerated supports/contact, full-domain feasibility, CFD and physical/structural performance are not verified by this study. Finite position/normal checks are not a formal global Hausdorff or curvature-continuity proof.
