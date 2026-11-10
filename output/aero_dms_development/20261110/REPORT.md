# DMS development milestone — 10 November 2026

The shared metrics, corrected actuator closure and a straight-blade DMS
development path are implemented. This is a checked software prototype,
not a validated performance evaluator. Actual CAD geometry and polars
remain unchanged and ineligible for production aerodynamic rankings.

## What works

- Signed torque, angular speed, power, Cp and Cq use explicit SI references.
  Cp equals signed TSR times Cq, including opposite motion and motoring.
- Phase means close the periodic interval without duplicating its endpoint.
- The actuator closure uses a published high-loading relation and a
  nonnegative wake-speed ratio across a in [0,1]. It is versioned separately
  from the complete DMS algorithm.
- Each upstream streamtube passes its computed wake inlet to the paired
  downstream streamtube. Each side solves its own blade-load/momentum balance.
- Missing polar inputs, absent admissible roots and ambiguous roots withhold
  performance metrics. The solver never clips failed induction into acceptance.

## Independent inputs and verification

The separate NACA0021 fixture comes from the [NLR catalog dataset](https://data.nlr.gov/submissions/311),
with source files, archive/text hashes, DOI and full license notice preserved
under `references/aero/naca0021_nlr311/`. Its provider-labeled Re270k and
Re2000k tables are interpolated within bounds. Negative angles use explicit
symmetric-airfoil parity. These are not polars for our CAD profiles, and
the high-Re source must not be described as entirely direct measurements.

Analytical tests check unloaded zero torque/wake recovery, manufactured
induction solutions, ambiguity, the closure branch gap, missing polar
coverage, signed metrics and periodic quadrature. A separate trigonometric
calculation checks the vector force and shaft moment on both rotor halves.
That check exposed and corrected an azimuth-label mapping mismatch before
release. Earlier preflight outputs remain distinguished from `checked/`.

## Reference formulation and declared choices

The closure follows [Ayati et al. (2019)](https://doi.org/10.5194/wes-4-653-2019),
equations 5–6; the same source describes the paired-streamtube structure.
The direct blade-passage weighting here uses kappa=1. A kappa=4 sensitivity
case is explicit because the paper uses that value. Thus this implementation
is not an exact reproduction of the paper's full model or validation results.

The prototype uses tangent-oriented, constant-radius straight blades,
uniform-height loading, midpoint azimuth quadrature and no streamtube
expansion. The searchable induction range is [0,0.95], declared in each run;
it does not cover every possible flow regime. The published piecewise
closure has a finite jump at its branch transition. Roots are bracketed
separately on each side and checked by residual, never across that jump.
A finite scan detects multiple bracketed roots but does not prove global
uniqueness or stability and may miss closely spaced or even-multiplicity roots.

## Recorded campaign

`checked/` is authoritative. Its source dimensions define an independent
three-blade rotor, not one of our helical designs. Density is a force scale;
viscosity is prescribed to obtain the requested diameter Reynolds number.
This does not reconstruct the pressure/temperature of a published experiment.

| Case | Streamtubes per rotor half | Outcome |
|---|---:|---|
| TSR=2, Re_D=1.95e6, kappa=1 | 30 | Incomplete; no admissible root |
| TSR=2, Re_D=1.95e6, kappa=4 | 30 | Incomplete; no admissible root |
| TSR=3, Re_D=1.5e6, kappa=1 | 15 | Numerically converged on this grid |
| Same TSR=3 case | 30 | Incomplete; no admissible root |
| Same TSR=3 case | 60 | Incomplete; no admissible root |
| Same TSR=3 case | 120 | Incomplete; no admissible root |

The coarse-grid number is retained in its JSON as a development diagnostic.
It is not a grid-independent prediction and is not a performance label.
Finer-grid failure is a failed refinement gate, not evidence that the
actual turbine is geometrically invalid or cannot operate.

The solver has no tip/end-loss, flow-curvature, dynamic-stall, support-drag
or pitching-moment corrections. No actual-design Cp curve, matched QBlade
comparison, rotor experimental validation or unsteady ripple is claimed.

## What remains before release

Investigate the cell balances and root-branch selection against an
independent implementation with matched polar tables and documented
streamtube quadrature. Resolve the no-root cells and demonstrate refinement
on a published reference case before promoting DMS. Separately, define signed
rotation and obtain credible broad-angle polars for our recovered profiles.
Then connect actual geometry, and implement AC as its own induction model.

Reproduce the development campaign with a new output destination:

```powershell
python -m aero.run_dms_development NEW_OUTPUT_DIRECTORY
python -m unittest discover -s tests
```

All 88 tests pass. This verifies the stated algebra, signs, input boundaries
and failure handling; it does not turn the failed refinement gate into a pass.
