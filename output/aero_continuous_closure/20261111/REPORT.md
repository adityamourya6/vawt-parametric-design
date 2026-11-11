# Continuous momentum-relation experiment

The continuous option resolves the three frozen cells whose force balance
was skipped by the piecewise jump. It does not repair the complete DMS
rotor calculation. All six full-rotor runs with this option remain incomplete
and retain null power metrics. The original closure is still the default.

## What changed

An explicit optional model uses the continuous Steiros–Hultmark relation,
as presented in [Ayati et al., equation 4](https://doi.org/10.5194/wes-4-653-2019),
together with its equation 6 wake relation:

\[
C_T(a)=\frac{4}{3}\frac{a(3-a)}{1+a},\qquad
U_w/U_{in}=\frac{1-a}{1+a}.
\]

This uses an existing published relation rather than smoothing or offsetting
the empirical branch. It omits the high-induction correction for wake
unsteadiness. Results above a=0.7 carry an explicit flag; numerical continuity
does not establish physical validity in that regime. The option is named
`steiros_hultmark_eq4_eq6_uncorrected_v1` and is never selected silently.

## Controlled comparisons

The same polar files, rotor dimensions, operating conditions, search domain,
root-scan nodes, tolerances and force kernel were used for both models.
`controlled/` holds the complete matched runs and a comparison manifest.

First, upstream-derived inlet values were frozen for the three previously
identified gap cells. Only the actuator relation was changed:

| Frozen cell | Continuous-model induction | Residual magnitude |
|---|---:|---:|
| TSR=3, 30-streamtube case | 0.702386 | <5e-16 |
| TSR=3, 60-streamtube case | 0.710434 | <5e-16 |
| TSR=2 source-geometry case | 0.711845 | <5e-16 |

All three roots are above a=0.7. These are mathematical solutions under
the uncorrected option, not experimentally verified cell states. The same
frozen cells still correctly fail under the original piecewise relation.

## Full-rotor outcome

Re-solving the upstream cells changes the downstream inlet; a frozen-cell
success cannot be substituted into the old complete-rotor result.

| Continuous-model run | Outcome |
|---|---|
| TSR=2, kappa=1, 30 streamtubes | Multiple upstream induction roots |
| TSR=2, kappa=4, 30 streamtubes | No admissible downstream root |
| TSR=3, kappa=1, 15 streamtubes | No admissible downstream root |
| Same TSR=3 case, 30 streamtubes | No admissible downstream root |
| Same TSR=3 case, 60 streamtubes | No admissible downstream root |
| Same TSR=3 case, 120 streamtubes | No admissible downstream root |

The continuous relation's loading ceiling differs from the corrected branch,
and its changed upstream solution alters wake inflow. Removing a jump alone
does not guarantee admissible balances. The previous coarse-grid piecewise
case still reproduces its numerical result in the matched control, but
remains ineligible because it fails refinement.

## Decision

Keep this as an explicit development option, with the high-induction
limitation visible. Do not promote either model, clip induction, remove
drag, accept multiple roots arbitrarily, or use these tables for our CAD
profiles. No CAD geometry or original polar input changed.

The next investigation must address coupled cell loading, near-edge behavior
and physically justified root selection against matched reference data.
Adding more iterations to the present formulation is not sufficient.
Actual-design evaluation additionally needs its signed-motion specification
and broad-angle polar data.

All 94 tests pass, including continuity, manufactured roots, unchanged
default behavior, matched-input checks and null metrics for incomplete runs.
This completes the option experiment, not aerodynamic validation.

Reproduce into a new directory:

```powershell
python -m aero.run_closure_experiment NEW_OUTPUT_DIRECTORY
python -m unittest discover -s tests
```
