# Baseline orientation and broad-angle polar feasibility

The geometry supports **rounded-edge-first opposite CAD rotation** as a
diagnostic choice under the current LE/TE convention. It does not establish
the actual operating direction. Both directions remain diagnostic pending
the user's choice; native CAD and geometric positive phase are unchanged.

Across all 17 baseline strips, LE-to-TE chord dot positive blade motion is
0.97084 to 0.97933. Rotation-induced relative flow has the opposite direction.
Positive CAD phase (-Y angular axis) therefore enters the assumed sharp TE
first; opposite phase (+Y axis) enters the assumed rounded LE first. This
describes rotation-induced flow, not every resultant wind direction at every
azimuth. Full relative flow includes ambient wind and eventual induction.

![Baseline section and solver convergence](qualification.png)

## New actual-section pilot

Used the unchanged baseline midspan section (station 8), Re=100,000,
Ncrit=9/free transition, 400 iterations and fresh XFOIL 6.99 process per angle.
Panels were varied without changing transition or geometry. Angles were
-20, -10, 0, 10, 20, 30, 40, 50 degrees.

| Panels | Saved converged points | Angles with saved convergence |
|---|---:|---|
| 160 | 2 / 8 | -20, 10 |
| 240 | 4 / 8 | -20, -10, 0, 10 |

Neither setting saved converged values at 20, 30, 40 or 50 degrees. Among
common successes, Cl differs by 0.0952 at -20 degrees and 0.0260 at 10
degrees. Solver convergence alone is therefore insufficient to establish
panel-independent coefficients, even for successful points.

This is one shape and Reynolds number. It cannot qualify all 17 baseline
shapes or cover a rotor cycle. Failed points retain null coefficients and raw
logs. No union across numerical settings, NACA substitution or fabricated
post-stall continuation is used.

The [official XFOIL primer](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt)
describes support for limited separation and reduced accuracy around/past
stall. These high-angle requests are feasibility diagnostics, not a claim
that the model is physically applicable to deep-separated flow if it converges.

## Consequence and next route

Actual-design aerodynamic eligibility remains false. Increasing the XFOIL
iteration count or filling gaps would not establish a reliable broad-angle
polar family. Retain XFOIL as a possible attached-flow diagnostic and develop
a separately verified section-CFD or measurement route for the required
separated-flow range. Any empirical 360-degree extension must be labelled
as an assumption and sensitivity-tested, not called measured/validated data.

The summary retains both signed-motion kinematic campaigns (provisional
4/6/8 m/s, TSR 2/3/4), exact shape identity, geometry hash and solver provenance.
Those sampled uninduced ranges are not induced-flow bounds or approved
physical operating conditions. A rounded-edge-first rotation recommendation
does not assert self-starting behavior or optimal performance.

## Reproduction

```
python -m aero.section_qualification PATH_TO_XFOIL_EXE NEW_OUTPUT_DIRECTORY
python -m aero.plot_section_qualification
python -m unittest discover -s tests -q
```

All solver point commands, paneled shapes, logs and available polar files are
retained with LF-normalized hashes; the executable binary hash is recorded.
No executable or temporary CAD files are committed.
