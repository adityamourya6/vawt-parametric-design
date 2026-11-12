# Downstream convention resolved for the TSR 2 fixture

Reproduce: `python -m aero.qblade_downstream_audit`.

## Main difference

Each downstream cell uses its paired upstream wake for kinematics, but its
loading coefficient agrees with a different denominator: the **mean upstream
equilibrium velocity**. For this uniform-height fixture the mean is over the
36 upstream azimuthal samples. This distinction explains the previous
downstream no-root failure without changing blade geometry or polars.

```
Ueq[i] = Uinf (1 - 2 a_up[i])
Uref_down = mean(Ueq) = 1.6856385774144442 m/s  # from native upstream
Vdown[i] = Ueq[i] (1 - a_down[i])
if Vdown[i] <= 0: Vdown[i] = 0.01 m/s
Ct_down[i] = N Fx_down[i] / (pi rho R Uref_down^2)
Ct_down[i] = classical/Buhl_F1(a_down[i])
```

The force and Buhl equations are listed in REPORT.md. The velocity floor is
**conditional on nonpositive velocity**; a positive velocity below 0.01 is
retained. This is not the same as max(V,0.01).

## Evidence and scope

- 29 interior positive-inlet downstream cells match the mean-wake/Buhl
  equation with maximum Ct residual 7.859e-5.
- Freezing only native upstream inputs, the diagnostic downstream replay
  matches all 36 native downstream speeds within 7.688e-5 m/s.
- All five negative paired wakes give native disk velocity 0.010000 m/s.
- Using native lift, drag and speed histories, independent torque integration
  gives Cp=0.38910587499 versus native 0.38910589: difference 1.501e-8.
  This checks force projection and integration, not independent prediction.
- A separate full 72-cell replay computes its own upstream and downstream
  states using the same polars and explicit inferred induction limits
  [0.01,0.99]. Cp=0.38909138883, about 0.00373% below native. Maximum
  disk-speed difference is 0.000392354 m/s.

Nine cells in that full replay are constrained boundary states, explicitly
labelled rather than called residual-qualified roots. The native finite
iteration tolerance accounts plausibly for the small remaining differences;
the exact current executable's update sequence has not been established.
The .01/.99 limits remain an inferred compatibility policy. The floor and
normalization are strongly supported by this fixture, not a universal physical
model for reversed flow.

The current GUI azimuthal graph variable list exposes streamwise and relative
velocity but no wake velocity output (searches: velocity, wake). The numerical
conventions above were therefore inferred and tested against exported native
histories, rather than directly reading an internal inlet variable.

## Implementation and provenance

`aero/qblade_downstream_audit.py` contains both the frozen-history diagnostic
and independent full replay. The original strict DMS solver and accepted CAD
remain unchanged. Input hashes and native project identity are in comparison.json;
downstream_audit.json and compatibility_replay.json retain cell-level results.

The [current QBlade theory](https://docs.qblade.org/src/theory/aerodynamics/dms/dmst.html)
documents upstream/downstream sequencing and the high-loading relation. It does
not explicitly specify the denominator/floor above. A previously archived
[legacy source fork](https://github.com/rmaugusto/qblade/blob/d56012fa3d0598c05ed52533e532369742dbf74a/src/XDMS/DData.cpp)
contains distinct paired kinematic and averaged loading velocities, conditional
nonpositive-velocity handling and iteration limits. That source is supporting
context, not proof of identity with the current CE executable. No vendor source
was copied into this implementation.

No aerodynamic-validation gate or actual-design gate is promoted. Next:
repeat the explicit compatibility calculation at TSR 2.5 and 3, preserve native
iteration-limit flags, and then test rotor-grid refinement. Current agreement
is limited to this independent straight NACA0021 fixture at TSR 2.
