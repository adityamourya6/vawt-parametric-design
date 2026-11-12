# Isolated TSR 2 cell comparison

The native UI selected MATCHED_STRAIGHT_0021 / MATCHED_NACA0021_DMS,
TSR 2.00, height label 0.006, with Isolate Blade Curve enabled. All three
raw exports contain 72 samples in chronological azimuth order. The isolated
induction export exactly identifies curve 0 in the previous archive.
The saved native reference project and its physics inputs were preserved.

Reproduce: `python -m aero.match_qblade_cells`. The comparison JSON records
export and native-project hashes. These rounded ASCII histories do not expose
QBlade's internal iteration state.

## Equations and agreement

For theta equal to exported azimuth, U=3.1 m/s, TSR=2:

```
V = U (1 - a_plot)
W_chord = TSR U + V cos(theta)
W_normal = V sin(theta)
alpha = atan2(W_normal, W_chord)
W = hypot(W_normal, W_chord)
Re = W c / nu
Fx = 0.5 rho c W^2 [Cd cos(theta-alpha) + Cl sin(theta-alpha)]
Ct_arc = N Fx / (pi rho R U^2)
Ct_projected = Ct_arc / sin(theta)           # original midpoint solver
Ct_Buhl = 4 a (1-a)                         # a <= 0.4
          8/9 - 4 a/9 + 14 a^2/9           # a > 0.4, F=1
```

Maximum differences: alpha 4.051e-6 degrees, W 4.197e-7 m/s,
Cl 7.985e-7 and Cd 9.276e-8. Cl/Cd use the archived full-angle
NACA0021 table with linear Reynolds-number interpolation. Export rounding
propagates through the independently recomputed alpha and W.

For 34 interior upstream native samples, max |Ct_arc-Ct_Buhl| is 8.674e-5.
This supports an arc-width loading convention for this fixture, without
establishing complete solver equivalence. At 2.5 and 177.5 degrees, residuals
are -0.02068 and -0.03685. Native a is about 0.00998 there. A lower-limit
iteration policy is a hypothesis, not verified.

The high-loading relation follows the documented F=1 inverse:
[QBlade DMS theory](https://docs.qblade.org/src/theory/aerodynamics/dms/dmst.html).
The arc-width inference comes from the exported cells, rather than an explicit
area equation on that documentation page.

## Reference option and remaining failure

Added explicit `loading_area_policy='arc'` and
`closure_model=CLASSICAL_BUHL_MODEL` options. Original defaults are preserved.
The reference closure declares classical wake ratio `1-2a`; no hidden clipping,
hybrid wake or fitted power correction is applied. Nonpositive upstream wakes
stop the run without releasing partial performance.

The full reference-option replay fails at a downstream cell paired with
upstream theta=62.5 degrees. Its inlet is 0.00225027 m/s; no induction root
exists in the declared [0,0.95] search domain. Five upstream native samples
have a>0.5 and would yield negative classical wakes. The replay stops before
reaching those samples. Native downstream inlet treatment must be established
before matching a full revolution or accepting power.

Next: determine QBlade's equilibrium/downstream inlet convention and boundary
iteration policy, then compare downstream root branches. No accepted Cp,
aerodynamic validation, actual-design promotion or CAD change is claimed.
All 105 project tests pass.
