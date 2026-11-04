# Native guided loft baseline, 4 November 2026

The separate blade loft reconstruction is complete and passes the checks below.
The original reference CAD file is unchanged relative to the tracked checkpoint
(Git blob 7d7c3a5e360675f5ae2a38c5f9a0706d0872b0e5).

## Construction

`python tools/run_native_loft.py --build-loft run14` created a new part from
recovered circular arcs, native cubic joining splines, independent datum planes,
and a new helical guide. No source body or surface control grid was copied into
the native loft. The input sketches are at 0, 205 and 410 mm; guide radius is
127.5 mm and total twist is 123 degrees.

The legacy SWB spline call was bypassed using native COM method dispatch.
Completed sketches are named through FeatureByPositionReverse, since ISketch
does not expose GetFeature. Native helix direction and start phase were corrected
after checking the actual guide curve: ReverseDirection=True and StartingAngle
15 degrees in this datum frame produce the required world-coordinate anchors.
Those CAD API angle settings are not the global top-profile angle of 75 degrees.

## Native CAD checks

- All three spline curves passed 101 independent sampled evaluations each;
  maximum discrepancy was 6.21e-14 mm. Each sketch has three segments.
- All three guide anchor residuals are below 6.61e-13 mm.
- All nine native loft connector landmarks agree within 2.28e-10 mm.
- ForceRebuild3 returned True; exactly one solid body was found.
- IBody2.Check3 reported zero faults.
- IBody2.GetMassProperties returned volume 399257.469882789 mm3.
- The saved part and IGES export reported zero errors and warnings. The tree and
  displayed solid were visually inspected in SolidWorks.

See `build.log` and `validation.json`. The historical final log line says
`profiles_verified`; `validation.json` records the correct `native_solid_created`
status. The runner now prints the report status for future runs.

## Comparison with the reference blade

`python tools/compare_native_loft.py run14` compares against the preserved
`reports/helical_baseline/source_sketches/rotor_recheck.igs` export. Both side
patches retain matching degrees, control-grid dimensions and parameter domains.
No spatial alignment is applied. At each corresponding normalized parameter,
the script independently evaluates the two exports.

The check uses a 101 x 97 grid plus 1000 seeded random points on each patch:
21,594 side-surface comparisons total. Maximum distance is 9.99997e-10 mm;
RMS distance is 1.64386e-10 mm. All four trimmed-face boundary loops were also
sampled at 501 points per constituent curve; maximum difference is 9.99997e-10 mm.
Both pass the explicit sampled tolerance of 1e-6 mm.

The sampled candidate envelope is approximately X [-133.2285, 114.8212] mm,
Y [0, 410] mm and Z [-39.3997, 132.0889] mm. The sampled reference envelope agrees
to numerical precision. These are sampled envelopes, not certified extrema;
the native approximate body box is recorded separately in `validation.json`.

Closed oriented meshes at 201 and 401 points per patch direction pass topology
checks. At resolution 401, reference volume is 399183.277837803 mm3 and candidate
volume is 399183.277837572 mm3: difference -2.30328e-7 mm3, approximately
-5.77e-11 percent. Each mesh's absolute volume changes with refinement; agreement
between these meshes does not establish their absolute volume accuracy or an
independent agreement of native-kernel mass properties.

See `comparison.json` for source hashes, per-patch distances, trim checks,
envelopes and both mesh resolutions. `surface_equations.json` is extracted from
the new loft export for numerical verification, after native loft creation.

## Scope and next step

This is a verified baseline reproduction at sampled points plus native candidate
body checks. It is not a global Hausdorff-distance bound, CFD validation or a
physical performance result. The previously identified arm/blade overlaps remain
an assembly concern; this output contains only one isolated blade.

Next, define independent design controls and dependent formulas, then test
controlled parameter perturbations on a separate experimental branch. Do not
treat successful baseline reproduction as evidence that parameter ranges are
feasible. The older root `NEXT_STEPS_HANDOFF.md` predates this completed loft.
