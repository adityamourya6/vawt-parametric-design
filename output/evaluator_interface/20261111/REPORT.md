# Evaluator interface v1 and accepted-design input checks

Implemented `aero/evaluator.py` with two explicit entry points.

## Supported reference calculation

```
from aero.evaluator import FIXTURE, OperatingPoint, evaluate_fixture
from aero.match_qblade_cells import REFERENCE

result = evaluate_fixture(
    dict(FIXTURE), OperatingPoint(3.1, 2.0),
    REFERENCE / 'vendor_export/Polars/NACA_0021_MultiRePolar.plr',
    motion_sign=1, azimuth_cells=288)
```

The result contains Cp, Cq, power in watts, torque in Nm, angular speed,
cell histories, constrained-state count and numerical-completion status.
Input geometry, operating conditions and the LF-normalized polar hash are
recorded. Positive CAD phase means angular axis -Y.

This backend implements the frozen straight fixture. It rejects changed
geometry, changed wind/fluid properties, another polar table, opposite rotation
and TSR outside [2,3], rather than accepting inputs its fixed equations do not
honor. The default 288-cell resolution lies within the previous refinement
campaign. Validation at three TSRs does not establish every intermediate TSR;
the range is an explicitly limited development domain.

The result always retains `actual_design_eligible=false` and
`aerodynamic_validated=false`. Numerical completion can include constrained
states. Returned reference-fixture power must not be relabelled as CAD power.

## Actual parametric geometry preflight

```
from aero.evaluator import OperatingPoint, preflight
result = preflight(geometry, OperatingPoint(3.1, 2),
                   polar_documents={}, motion_sign=None)
```

The preflight checks SI/schema identity, station order, height integration
weights, positive reference dimensions/chords, finite positions, orthonormal
right-handed strip frames, span and rotation-axis conventions. Malformed
geometry raises ValueError. It checks section shape IDs against supplied polar
documents and uses the existing PolarFamily provenance/qualification checks.
Missing or unqualified section data produce named blockers.

When a motion sign is explicitly provided, it computes sampled uninduced
Reynolds/incidence ranges. Available qualified polar families are queried at
72 phases per station; coverage failures are counted and block evaluation.
These samples do not bound every induced-flow query. No extrapolation or
substitution of NACA reference polars for the custom profiles is performed.

An actual-geometry DMS adapter remains unqualified and is explicitly listed
as a blocker, even if all polar inputs are supplied. The interface does not
silently replace a twisted variable-section blade with a mean straight rotor.

## Current accepted-design results

All ten accepted geometry exports pass the structural input checks. Each
contains 17 distinct section shape IDs. All ten correctly withhold metrics
with these blockers:

- Rotation convention remains unconfirmed for actual aerodynamic use.
- Qualified actual-section polar documents were not supplied to this preflight.
- The actual-geometry DMS adapter has not been qualified.

This example deliberately supplies no polars: it inventories exact section
requirements without treating previously incomplete diagnostic XFOIL runs as
qualified data. An absent supplied family does not claim that no diagnostic
file exists elsewhere. Operating conditions are provisional input examples,
not inferred approval of physical conditions.

## Reproduction and next implementation

```
python -m aero.evaluate_study output/evaluator_interface/repeat
python -m unittest discover -s tests -q
```

The runner refuses to overwrite its output directory and archives a reference
example plus one preflight per accepted design. The summary includes source
hashes and each preflight links its exact geometry file/hash. Accepted CAD,
reference inputs and strict solver defaults are unchanged.

Next implement and benchmark the horizontal-strip CAD adapter with controlled
synthetic geometry, then qualify actual-section polar generation and the
rotation/leading-edge convention before releasing baseline power predictions.
An actuator-cylinder model still requires separate implementation/benchmarking.
