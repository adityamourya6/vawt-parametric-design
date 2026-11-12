# Azimuthal refinement of the QBlade compatibility fixture

All 15 runs completed: TSR 2, 2.5 and 3 at 72, 144, 288, 576 and 1152
midpoint azimuthal cells per revolution. The same polars, root scan, closure,
induction limits and velocity policy were held fixed.

| TSR | Cp at 72 cells | Cp at 1152 cells | 72-to-1152 change relative to finest | 576-to-1152 change | Constrained cells at finest |
|---|---:|---:|---:|---:|---:|
| 2 | 0.38909139 | 0.38890935 | 0.04681% | 0.002651% | 149 / 1152 |
| 2.5 | 0.51940538 | 0.51951379 | 0.02087% | 0.000446% | 141 / 1152 |
| 3 | 0.44335653 | 0.44338148 | 0.00563% | 0.000702% | 150 / 1152 |

![Cp and successive changes](refinement.png)

## Interpretation

The compatibility fixture is stable with respect to the tested azimuthal
resolution. All TSRs pass the declared engineering screen: each of the final
two successive Cp changes must be below 0.5%. This threshold was a numerical
screen for this campaign, not a pre-existing aerodynamic acceptance standard.
Actual final changes are substantially smaller, as shown above.

Constrained states remain about 12-13% of samples at the finest grid. Refining
the grid does not remove the inferred QBlade induction-limit/conditional
velocity-floor policy. Root-qualified cells have residual magnitudes below
1.3e-11; endpoint-constrained states are separately labelled and do not count
as residual-qualified roots. No unresolved root branch stopped these runs.

Changes are not strictly monotonic, especially at TSR 2. Piecewise polar
interpolation and constrained-state transitions prevent assuming a smooth
asymptotic error expansion. No Richardson order or uncertainty bound is claimed.
The root scan remains finite; this campaign varies azimuthal discretization,
not root-scan density, solver tolerances, height resolution or aerodynamic
model assumptions. It does not establish global uniqueness of roots.

## Reproducibility and validation scope

`python -m aero.qblade_refinement` creates the archive and refuses to overwrite
an existing destination. Repeat into another destination using:

```
from pathlib import Path
from aero.qblade_refinement import refinement
refinement(Path('output/qblade_refinement/repeat'))
```

`python -m aero.plot_qblade_refinement` renders the archived results. Every run
retains all cell states, residuals, paired inlets and torque contributions.
The summary records LF-normalized source hashes. Polar and fixture provenance
remain in the previous QBlade reference manifest; no reference inputs changed.

All 111 project tests pass, including independent checks of wake pairing,
mean-wake loading reference, torque-to-Cp normalization and gate separation.
The plot was visually inspected. Accepted CAD and the strict DMS defaults
remain unchanged.

This establishes numerical stability for the constrained straight NACA0021
compatibility fixture. It does not validate the intended CAD rotor, physical
performance or reversed-flow treatment. Native TSR 2.5 and 3 iteration-limit
flags from the preceding campaign remain unresolved reference limitations.

## Recommended next step

Package the fixture's explicit conventions and numerical qualification into a
versioned evaluator interface, keeping numerical completion, constrained states
and aerodynamic eligibility separate. Applying it to the actual parametric
rotors still requires qualified actual-section polars and a declared rotation
convention. The actuator-cylinder evaluator needs its own independent benchmark.
