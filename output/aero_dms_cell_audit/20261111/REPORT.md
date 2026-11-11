# Why the DMS development runs failed

The five previously failed cases now have specific diagnoses. Three fail
because the chosen piecewise momentum formula jumps past the required
balance. Two have positive residual throughout the sampled induction domain.
This is a development-model problem; it does not invalidate our CAD models.
No repaired Cp or actual-design prediction is released.

![Failed-cell residuals](residuals.png)

## Independent replay

For each archived run, the last failed cell was replayed with its exact
geometry, operating condition, upstream-derived inlet and source polars.
A separate scalar velocity triangle and trigonometric force projection was
compared against the existing vector cross-product calculation at 1,003
induction samples per case. Their maximum difference in dimensionless
loading is 8.89e-15. This rules out a material scalar/vector mismatch for
these sampled cells; both calculations still share the same polar inputs.

The diagnostic residual is blade loading minus actuator momentum loading.
A converged cell needs this residual to reach zero within a continuous
formula branch. The source formula is implemented as published in
[Ayati et al. (2019), equations 5–6](https://doi.org/10.5194/wes-4-653-2019).
It is a selected model, not a guarantee that every cell admits a solution.

## Three cases encounter a formula gap

At induction a=0.7 the two branches give different momentum coefficients:
approximately 1.26275 on the left and 1.34014 on the right, a jump of 0.07740.

| Frozen case | Residual immediately left | Residual immediately right |
|---|---:|---:|
| TSR=2 source-geometry case, kappa=1 | +0.05465 | −0.02274 |
| TSR=3, 30 streamtubes | +0.01142 | −0.06598 |
| TSR=3, 60 streamtubes | +0.04290 | −0.03449 |

The sign change occurs across a discontinuity. A root finder allowed to
cross it could return a value near 0.7 even though the force balance remains
nonzero. The solver correctly refuses that result. More iterations or
looser tolerances would not make it a residual-qualified solution.

## Two cases exceed the sampled closure loading

The TSR=3 / 120-streamtube case first fails in a downstream cell at 0.75°.
The kappa=4 source-geometry case first fails downstream at 3°.
Both have positive residual at every dense scan point in [0,0.95].
At a=0.95 the residuals are approximately +6.4499 and +0.3833 respectively.
Extending the midpoint control to a=0.995 still leaves positive residuals.
This is sampled evidence, not a mathematical proof of absence over every
possible flow regime or every continuous interval.

These cells sit near the rotor edge, where projected streamtube area is
small. Tangential drag then contributes strongly relative to that area.
A zero-drag control changes the kappa=4 case's a=0.95 residual from +0.3833
to −1.5858. That identifies a drag contribution to the loading problem;
removing drag would change the physics and is not a repair.

## Cell integration and polar coverage controls

An eight-point Gaussian integration of blade force over each finite cell,
using exact projected width, was evaluated at selected induction values.
The upstream-derived inlet and induction were held fixed, so this isolates
local quadrature rather than rerunning the whole rotor.

For the three gap cases, the left residual remains positive under this
control and the branch jump still skips zero. For the kappa=4 case, the
a=0.95 residual remains positive (+0.4052).

Some Gauss points near the edge fall below the polar fixture's slightly
positive minimum drag-table incidence. Those controls are explicitly
unavailable; valid midpoint controls remain separately recorded. No table
endpoint is silently snapped or extrapolated. The diagnostic separates
unavailable data from a computed residual, rather than allowing one failed
control to hide the others.

## Reference implementation review

The [legacy QBlade DData source](https://github.com/rmaugusto/qblade/blob/master/src/XDMS/DData.cpp)
was inspected read-only. `reference_review.json` pins the exact commit,
URL and file hash. The inspected paths use a different classical/high-loading
update and clamp an iteration variable. They do not implement our literal
Ayati branch switch or our residual-qualified root acceptance.

This is a source-structure comparison, not a matched numerical QBlade run.
The fork is historical and must not be represented as current QBlade CE.
Its clipping is not copied into our solver as a way to hide failed balances.

## Code correction and next implementation decision

New failed DMS results now retain closure identity, streamtube count,
loading factor and search limit. The previous incomplete-return path omitted
these controls; historical audit inputs are resolved explicitly from the
frozen named campaign. Original result files remain unchanged.

The next solver change should be an explicitly versioned, assessed
continuous high-loading model, tested against a matched reference case.
Smoothing the published formula without assessment would change the model.
The near-edge cell formulation and polar coverage must also be resolved;
closing the branch gap alone does not fix those cells. Until these checks
pass, strict failure handling and null performance remain appropriate.

All 91 tests pass. They cover scalar/vector agreement, finite-cell limiting
behavior, preserved failure metadata and replay of the observed categories.
They do not establish aerodynamic validation or a passed refinement gate.

Reproduce from the repository root, using a new audit output directory:

```powershell
python -m aero.dms_cell_audit NEW_OUTPUT_ROOT/checked
python -m aero.plot_dms_cell_audit NEW_OUTPUT_ROOT
python -m unittest discover -s tests
```
