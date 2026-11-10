# Polar coverage and motion diagnosis

The prerequisite investigation is complete. It found two separate obstacles:
incomplete numerical convergence on some actual sections, and a much wider
incidence range than the initial small-angle probes cover. No aerodynamic
performance result is released by this step.

![Actual sections, motion and solver convergence](diagnosis.png)

## What was tested

The unchanged accepted geometry supplied all ten designs, 17 height stations
each. The provisional plan's 4/6/8 m/s winds and TSR 0.5 to 4 were sampled at
360 azimuths, at the quarter-chord reference positions. Air properties were
rho=1.225 kg/m³ and mu=1.81e-5 Pa·s. These are zero-induction kinematics,
not bounds on the eventual induced velocities or predictions of torque.

Across those sampled cases, Reynolds numbers range from approximately
1,763 to 291,963. The earlier Re=500,000 run is therefore not representative
coverage of this provisional operating grid. Near local cancellation of
wind and blade velocity, Re can approach zero; sampled minima are not
continuous lower bounds. Fractions below count uniformly sampled stations
and azimuths, not energy-weighted contributions.

## Motion convention needs an explicit aerodynamic decision

The CAD's positive phase moves +X toward +Z, about −Y. This is a geometric
coordinate convention; it does not prove that the intended turbine must run
in that direction. With the currently assumed rounded-side leading edge and
sharp-anchor trailing edge, the baseline chord points nearly along positive
blade motion: chord dot unit motion is 0.971–0.975 at the three original
sections. The rotation-induced relative wind therefore approaches the sharp
edge first. This conclusion follows from the exported frames and cross
product, not from an XFOIL residual.

For the baseline at TSR=2, all sampled strip/azimuth points are outside
±20° under positive motion. An opposite-motion diagnostic, with identical
geometry and signed omega reversed, reduces the incidence range across the
baseline stations to approximately −22.4° to +47.3°; about 49.9% remain
outside ±20°. Even at TSR=4, that range is −4.6° to +29.9°, with 34.4%
outside ±20°. At low TSR, reverse flow remains possible in either direction.

This does not establish a geometry defect, an optimal rotation direction,
or self-starting behavior. It establishes that positive CAD phase cannot
silently be treated as an approved aerodynamic motion policy. Both motion
diagnostics are archived. The geometric convention and production force
signs are unchanged. A future operating specification must explicitly choose
signed rotation and record whether the sharp edge is intended to lead.

## Controlled convergence experiment

All four runs use the same actual baseline bottom section, Re=100,000,
Ncrit=9, free transition, 400 iterations, fresh process per angle, and the
same five requested incidences (−8°, −4°, 0°, 4°, 8°).

| Panels | Numerical VACC | Saved converged points |
|---|---|---:|
| 160 | default | 2/5 |
| 160 | zero | 2/5 |
| 240 | default | 4/5 |
| 240 | zero | 3/5 |

Panel resolution and acceleration each change which points converge. No
configuration completes this five-angle test. The union of successful
points across settings is not a panel-independent validated polar and is
not merged into a production table. For example, at −8°, Cl varies from
−0.1912 to −0.2443 across settings despite saved convergence.

## Representative shapes and transition sensitivity

Separate three-angle probes (−4°, 0°, 4°) use 240 panels, 400 iterations,
Re=100,000 and default VACC:

| Actual section and transition assumption | Saved points |
|---|---:|
| Baseline bottom, Ncrit=1 | 3/3 |
| Baseline bottom, trips at x/c=0.05 on both sides | 3/3 |
| Baseline s=0.25, Ncrit=9 / free transition | 3/3 |
| Baseline s=0.5, Ncrit=9 / free transition | 3/3 |
| C03 bottom, Ncrit=9 / free transition | 3/3 |
| Four-blade C02 s=0.25, Ncrit=9 / free transition | 2/3 |

Changing Ncrit or adding trips changes physical assumptions. The improved
convergence does not justify replacing free-transition results or equating
Ncrit with a particular inflow turbulence percentage. Success for some
sections also does not establish coverage for all intermediate shapes.

The [official XFOIL primer](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt)
describes a coupled boundary-layer method supporting limited separation,
not arbitrary separated reverse-flow operation. It also discusses low-Re
numerical acceleration, panel resolution and transition sensitivity. These
experiments test those controls; they do not establish physical accuracy.

## Decision and implementation consequence

Do not run the 480-design/operating-point DMS+AC campaign with these tables.
Do not fill missing angles with zero, substitute a NACA section, or promote
changed transition settings simply because they converge.

The next useful implementation step is the shared metrics and benchmark
evaluator path using independently sourced benchmark geometry/polars. It can
verify DMS mathematics while actual-design evaluation remains gated.
For the accepted designs, explicitly define signed operating motion, then
obtain an assessed broad-angle polar route: suitable section measurements
or targeted section calculations, with any empirical 360° extension labeled
and sensitivity-tested. Broad-angle separated-flow calculations will need
their own mesh/time/transition verification. Full-rotor CFD is still a later
tier; these probes do not require changing accepted CAD.

## Reproduction and validation

From the repository root:

```powershell
python -m aero.coverage output/aero_foundation/20261109/accepted_sections NEW_POSITIVE_OUTPUT
python -m aero.coverage output/aero_foundation/20261109/accepted_sections NEW_OPPOSITE_OUTPUT -1
python -m aero.polar_probe PATH_TO_XFOIL_EXE NEW_MATRIX_OUTPUT
python -m aero.polar_probe PATH_TO_XFOIL_EXE NEW_REPRESENTATIVE_OUTPUT representative
python -m aero.plot_polar_diagnosis output/aero_polar_diagnosis/20261109
python -m unittest discover -s tests
```

Output destinations must be new to preserve prior evidence. Each actual
polar records request, executable hash, converged/missing status, raw commands,
solver logs and portable text hashes. Coverage exports identify their source
geometry and its hash. Tests include analytical relative-speed limits,
signed motion, undefined zero-speed incidence and archived evidence hashes.
