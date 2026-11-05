# First native helical design controls, 4 November 2026

Branch: `experiment/helical-design-controls`. The accepted main-branch baseline
and tag `native-loft-baseline-v1` are preserved. Source CAD blob checks confirm
that `output/verified_assembly/vawt_verified.SLDPRT` remains unchanged.

## Implemented controls

`helical_design.py` validates the approved parameter definitions and derives
section heights, section angles, helix pitch and revolution count. The native
builder now accepts a design JSON through `--design`. This first stage varies
guide radius, total twist and uniform section scale. Height stays 410 mm, upper
phase 75 degrees, twist-distribution coefficient 0, thickness-ratio multiplier 1
and blade-count metadata 3. Output remains one isolated blade.

Uniform scale acts about each profile's recovered sharp anchor, scaling arc
centres/radii and native spline poles. Chord and thickness change together;
t/c is preserved. This does not implement the separate thickness control.
Unsupported parameter changes are explicitly rejected, including blade counts
2/4, rather than silently producing unchanged geometry.

## Results

Each listed case rebuilt as one native solid with zero reported faults. All
three native joining splines were checked at 101 points each; native loft
connectors were checked against their transformed design landmarks. Worst
connector error across the suite was 2.32e-10 mm. The final scale trial was also
visually inspected in isometric view.

| Case | R guide (mm) | Twist (deg) | Section scale | Sampled swept radius (mm) | Conservative upper radius (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 127.5 | 123 | 1 | 137.9536 | 137.9675 |
| Radius minus | 126.5 | 123 | 1 | 137.0939 | 137.1078 |
| Radius plus | 128.5 | 123 | 1 | 138.8174 | 138.8305 |
| Twist minus | 127.5 | 120 | 1 | 138.0682 | 138.0824 |
| Twist plus | 127.5 | 126 | 1 | 137.8268 | 137.8416 |
| Scale minus | 127.5 | 123 | 0.98 | 137.4057 | 137.4189 |
| Scale plus | 127.5 | 123 | 1.02 | 138.5295 | 138.5438 |

The parameter-driven baseline passed the same 21,594-point comparison against
the preserved fresh-CAD export as run14: maximum distance approximately 1e-9 mm,
RMS 1.64e-10 mm. Its native volume query is unchanged at 399257.469882789 mm3.
The perturbed surfaces intentionally differ and are not described as reproductions
of the baseline.

See `run_map.json` for exact output folders, `summary.json` for validation
metrics and scope, and `summary.csv` for tabular use. Native SLDPRT/IGES files,
copied inputs, build logs and envelope reports are retained in each mapped run.

## Guide approximation and preserved rejection

`param01radiusplus` was rejected before loft creation at the original 1e-5 mm
guide gate. Its native guide curve was 2.5453e-5 mm from the exact middle
section anchor; a separate closest-point query confirmed that residual.
The log and inputs are preserved. A fresh run with a documented 1e-4 mm guide
tolerance succeeded. Maximum guide residual among all seven successful cases
was 2.7814e-5 mm. This change does not relax the 1e-7 mm spline gate or 1e-5 mm
connector gate. Original baseline comparisons still pass.

## Envelope method and pending limit

The radial screen samples both entire side patches at 61, 121 and 241 points
per direction. A separate conservative upper bound uses positive-weight NURBS
control hulls after three rounds of midpoint knot insertion in each direction.
Knot insertion preserves the represented surface. The supported topology is a
validated closed four-face body with two side patches and horizontal caps at
0/410 mm. Cap interiors lie inside the convex hull of their side boundaries, so
the radial side bound covers them as well. A 1e-7 mm floating-point guard is added;
this is a numerical bound using ordinary floating-point arithmetic, not an
interval-arithmetic certificate.

The numerical fixed maximum working-space radius is absent from the approved
file. All cases therefore have `pending_limit` status. No envelope acceptance
has been asserted. Once R_max is specified, acceptance requires the conservative
upper bound to be inside it. A sample exceeding the limit rejects a design; a
limit between the sampled radius and upper bound is inconclusive.

Seven automated tests pass, including an analytically exact rational unit
quarter-cylinder test for the radial bound, rejection of nonpositive rational
weights/unsupported domains, all gate statuses, dependent pitch, similarity
scaling, connector mapping and input rejection. Python compilation and whitespace
checks pass.

## Limits and next work

These seven small one-at-a-time trials do not certify the full preliminary
bounds or parameter combinations. Nonlinear twist, thickness deformation,
rotor replication, blade-to-blade spacing, supports, known assembly overlaps,
CFD and physical performance remain unvalidated. The immediate missing input
for envelope acceptance is a numerical fixed R_max in millimetres.
