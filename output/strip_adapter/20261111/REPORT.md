# Horizontal-strip CAD adapter: controlled verification

Implemented `aero.strip_dms.strip_dms(geometry, polars_by_shape, operating,
motion_sign, streamtubes=36, closure_model=MODEL, a_max=0.95)`.

The adapter consumes the existing SI station schema: quarter-chord positions,
chord/normal frames, section shape IDs, local chords and horizontal-height
integration weights. It preserves each station's pitch/frame and uses the
correct polar provider for that shape ID. No mean-radius/chord substitution
is made. Angular speed is shared by all stations:

```
omega = motion_sign * TSR * Uinf / R_reference
radius[j] = hypot(quarter_chord_x[j], quarter_chord_z[j])
phase = target_streamtube_azimuth - station_reference_azimuth
r, chord_axis, normal_axis = rotate(phase) * station_geometry
W = Udisk * X_axis - cross([0, -omega, 0], r)
alpha = atan2(W.normal_axis, W.chord_axis)
Re = |W_horizontal| * chord[j] / nu
Ct_blade = N * Fx_per_height / (pi * rho * radius[j] * sin(theta) * Uinlet^2)
Ct_blade = actuator_closure(a)
Udisk = Uinlet * (1-a)
Udownstream_inlet = Uupstream_inlet * closure_wake_ratio(a_up)
Q = sum_j sum_cells N/(2*n_streamtubes) * dY[j] * shaft_torque_per_height
P = omega * Q
Cp = P / (0.5 * rho * Uinf^3 * A_reference)
```

The cells are paired by transverse position within each height strip. Upstream
and downstream chord frames are evaluated at their actual rotated positions.
The reference geometry in the input controls coefficient normalization; local
quarter-chord radii control streamtube widths and blade velocities.

## Controlled results

| Case | Cp | Difference from strict straight solver |
|---|---:|---:|
| Straight, three height stations | 0.3030661837899611 | 0 |
| Nonlinear phase offsets 0, 0.3, 1.2 rad | 0.3030661837899608 | -2.78e-16 |

All station induction histories also match the strict straight reference
within 1e-11. A separate variable-radius/variable-chord test matches the sum
of independently solved straight strips at their correct local TSRs, using a
controlled analytic polar. This checks shared omega and dY weighting.
Missing shape providers and invalid zero-radius strips are rejected. A polar
coverage failure yields an incomplete rotor with null metrics.

Mean performance is invariant to a pure spanwise phase shift in this steady
independent-strip approximation. That test does not validate torque ripple,
interaction between height stations, or the physical benefit of helical twist.
Pitch and section-shape changes can still alter mean loads.

## Method and eligibility boundaries

This adapter uses the original strict projected-width Steiros-Hultmark
development route, with residual-qualified roots and no QBlade clipping.
Consequently its Cp is not expected to equal the separate arc-width/Buhl
QBlade compatibility fixture. This checkpoint verifies geometry adaptation
against the same strict equations; it does not claim a new external benchmark.

The approximation integrates horizontal dY strips without multiplying by
reference-line arc length. It omits inclination corrections, dynamic stall,
tip loss, supports and pitching moments. The omission of Cm matches the
straight development benchmark and remains explicit in result metadata.
Finite root scans cannot prove global root uniqueness.

Actual-design and aerodynamic-validation gates stay false even when numerical
roots converge. The evaluator preflight continues to flag actual-geometry
adapter qualification as incomplete: controlled software consistency is not
physical validation for our CAD shapes. Actual-section polars and rotation /
leading-edge convention remain prerequisites for meaningful CAD evaluation.

## Reproduction

`python -m aero.strip_benchmark` creates this archive and refuses to overwrite
it. Repeat with `benchmark(Path('output/strip_adapter/repeat'))` from
`aero.strip_benchmark`. Source hashes and reference histories are archived.
All 118 project tests pass. No native CAD or strict straight defaults changed.

Next qualify the actual section orientation/rotation and generate sufficiently
complete polar families, then run a clearly labelled baseline diagnostic with
this adapter before considering design rankings.
