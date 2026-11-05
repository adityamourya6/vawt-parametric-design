# Nonlinear twist distribution: implementation and validation

The [implementation plan](../../../plans/nonlinear_twist_implementation.md) is
implemented on `experiment/helical-design-controls`. The guide, three input
profile frames and recovered connector targets now share the quadratic angle
law. Native source CAD and the accepted main-branch baseline are preserved.

## Law and meaning

Let s=Y/H, with bottom s=0 and top s=1. The current file's Phi is a positive
twist magnitude; the proposal's signed twist is -Phi for the verified blade:

```
theta(s) = theta_top + Phi*(1-s-a*s*(1-s))
dtheta/ds = -Phi*(1+a*(1-2*s))
G(s) = [R*cos(theta), H*s, R*sin(theta)]
```

Angles convert to radians in trigonometric functions. End angles and total
twist are fixed. Positive a moves angular change toward the bottom, negative a
toward the top. The middle angle becomes theta_top+Phi*(0.5-a/4). Because
|a|<=0.4, progression is monotonic throughout the approved proposal interval.

The middle section stays at H/2=205 mm. Its position and radial/tangential axes
move with the new angle, and all three recovered connector chains follow those
same dependent frames. Chord scale and the previously implemented thickness
map apply in those local frames. Input profiles remain the recovered three
different shapes. This does not prescribe every finished-loft section as a
rigidly rotated copy of a single airfoil.

For a!=0 there is no constant-pitch helix. The equivalent local pitch magnitude
is `360*H/[Phi*(1+a*(1-2*s))]`. A constant `helix_pitch_mm` is therefore null;
mean pitch, total revolutions and bottom/middle/top local pitches are retained
as derived metadata. For a=0 the original native helix path is retained.

![Analytic angle and rate distribution](twist_law.png)

The plot illustrates the law, not certification of native feasibility at its
endpoint coefficients.

## Guide construction and rejected API attempts

The native equation-curve API was tested first. Two integration issues were
identified and corrected: closing the sketch invalidated its temporary curve
handle, and equation length literals use document length units rather than the
metres used by numeric sketch APIs. The corrected equation curve still had a
0.000278448 mm maximum sampled residual, above the existing 0.0001 mm guide
tolerance. It was rejected. Its inputs, log, failure record and 1001 samples
remain in twist05positive3. The earlier handle/unit diagnostic attempts are
also retained. A separate temporary-reference-handle issue in the helix path
was fixed by keeping the reference curve and edge owners alive.

The production nonlinear path uses one native 3D spline through 101
Chebyshev-Lobatto fractions of the analytic guide, concentrated near the ends.
These points are all dependent on the design. There are no new free guide-point
variables. Numeric coordinates use metres; three-dimensional native coordinates
are checked after sketch closure. No approximation tolerance was loosened.

Each guide is independently checked at 1001 native curve parameters. The
comparison evaluates the law at each native sample's actual height, rather
than assuming its native parameter is proportional to height. Additional
closest-point checks enforce all three profile intersections. Reports include
radius and coordinate residuals, angle error, endpoints, total twist and sampled
monotonicity; CSV files retain the measurements.

The nonlinear and spline-identity guide residuals are below 9.36e-7 mm in the
declared trials. The unchanged native helix control's dense residual is
4.20e-5 mm, also below the unchanged 1e-4 mm guide gate.

## Native trials

R_max remains 137.9674914715258 mm and H remains 410 mm. Except for the combined
case, Phi=123 degrees, section scale=1 and k_t=1.

| Case / run | Guide radius (mm) | a | Middle angle (deg) | Native/radial outcome | Conservative outer radius (mm) |
| --- | ---: | ---: | ---: | --- | ---: |
| base / twist06base | 127.5 | 0 | 136.5 | Pass; original helix | 137.967491 |
| identity / twist06identity | 127.5 | 0 | 136.5 | Native/radius pass; strict reproduction fails below | 137.957268 |
| positive / twist05positive4 | 126.5 | +0.1 | 133.425 | Pass | 137.484232 |
| negative / twist06negative | 126.5 | -0.1 | 139.575 | Pass | 136.682795 |
| low / twist06low | 126.5 | -0.4 | 148.8 | Guided loft failed after valid guide/profile checks | unavailable |
| high / twist06high | 126.5 | +0.4 | 124.2 | Valid solid; rejected outside R_max | 138.296693 |
| combined / twist06combined | 125 | +0.1 | 132 | Pass | 137.160436 |

The combined case uses Phi=120, section scale=1.02 and k_t=1.02, with about
0.807056 mm conservative radial clearance. It verifies all five implemented
continuous controls together at this one candidate. An editable equivalent
input is `designs/helical_nonlinear_candidate.json`.

Completed lofts have one solid and zero reported native faults, rebuilt
successfully, and passed profile and transformed connector checks. Ordinary
cases have 303 native joining-spline samples; the combined rational-thickness
case has 909 native curve samples. The ±0.4 guide checks pass; their different
native/radial rejections must not be represented as guide-accuracy failures or
proof of global infeasibility. Their reports are retained.

`summary.json` and `run_map.json` identify exact outputs. The candidate gate now
requires dense guide evidence for nonzero a, checks that the declared guide
anchors match the design, and rejects missing or inconsistent guide evidence.
Its acceptance is explicitly limited to the native isolated blade and radius.

## Baseline and precision limitation

The normal production a=0 control still passes 21,594 corresponding surface
comparisons against the preserved reference: maximum approximately 1e-9 mm.

The forced spline-guide a=0 identity experiment does **not** reproduce that
original loft at the strict 1e-6 mm sampled tolerance. Its maximum corresponding
normalized-UV difference is 0.00595258 mm, RMS 0.00205769 mm. A separate
bidirectional constrained closest-point comparison, with analytic NURBS
derivatives, yields maximum sampled corresponding-patch projection distance
0.00587822 mm over 2228 samples. That also fails the separately recorded
1e-4 mm sampled projection criterion. These local projections are not a
certified global Hausdorff bound. Matched 401 meshes differ in volume by about
0.354964 mm3; native mass-query approximations are not exact volume truths.

A further experiment wrapped the same guide in a native reference-curve
feature. Its sampled geometry is identical to the plain spline-guide identity;
the wrapper did not remove the loft difference. The wrapper experiment and
direct mapped-surface comparison are retained in twist06refidentity.

Therefore a=0 continues to use the original helix. The alternate guide's
approximately 0.006 mm loft representation effect is a real precision
limitation near a=0; a continuous match to the original native loft below that
scale has not been established. Passing guide, body and radius checks does not
imply exact baseline reproduction. The failed identity comparisons are
preserved without changing the strict baseline tolerance.

## Tests, workspace and use

Twenty-eight automated tests pass: fixed endpoints and total twist, shifted
midpoint, derivative sign and numerical derivative agreement, local pitch,
zero-law identity, connector mapping, rejection of a wrong linear guide,
document-unit regression, matching guide evidence and the existing thickness /
native / radial gates. The surface-projection Jacobian is checked against
finite differences. Compilation and whitespace checks pass.

The combined model was visually inspected in isometric view. The cleanup log
records closing 12 idle generated documents, leaving only that accepted model
open and active. Saved CAD files were not deleted, and the original reference
blob is unchanged.

For a fresh run in a running SolidWorks session:

```powershell
python tools/run_native_loft.py --build-loft mynonlinear --design designs/helical_nonlinear_candidate.json
python tools/screen_helical_envelope.py mynonlinear
python tools/verify_helical_candidate.py mynonlinear
```

Use a new run name to preserve prior evidence. The native trial runner accepts
a new `--series` prefix for independent reproduction. The full approved domain
and parameter combinations are not certified. Blade-count replication, rotor
spacing, supports, known assembly overlaps, CFD and physical performance remain
outside this step.

API references: [native equation curves](https://help.solidworks.com/2017/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.isketchmanager~createequationspline2.html),
[native spline points](https://help.solidworks.com/2018/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISketchManager~CreateSpline2.html),
[document units](https://help.solidworks.com/2020/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDoc2~GetUnits.html).
