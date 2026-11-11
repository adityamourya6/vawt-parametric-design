# Coupled DMS cell-integration and domain experiment

Finite-cell integration is now available as an explicit DMS development
option. It integrates both force and shaft torque at their actual node
positions and uses exact projected cell width. The original midpoint
option and default induction limit remain unchanged.

This experiment does not establish a usable actual-design evaluator.
It separates cell integration, search-domain limits and polar coverage.

## Full-rotor integration comparison

The same six independent-fixture cases were run with 1, 4 and 8 quadrature
points for each of the two momentum relations: 36 runs in total. One point
preserves the original midpoint rule. Higher orders use Gaussian force
and moment integration with exact projected width. Only that declared
integration policy changes between orders.

The three coarse, 15-streamtube piecewise runs converge numerically, with
Cp approximately 0.303066, 0.303883 and 0.303896 respectively. Their four-to-eight
point difference is about 0.0044%. These are independent development-rotor
diagnostics, not predictions for our CAD models. Their finer streamtube
grids remain incomplete, so no value passes the rotor-refinement gate.

All 30/60/120-streamtube cases remain incomplete under both momentum
relations and all three integration orders. Thus midpoint integration
alone does not explain the failures. A single successful cell-integration
comparison cannot establish full rotor resolution independence.

## Search-domain extension

The continuous relation with eight-point integration was also tested at
maximum induction 0.99 and 0.999, adding 12 full-rotor runs. These are
explicit controls, not new defaults.

At 0.99 the coarse 15-streamtube case converges numerically, while its
30/60/120 refinements remain incomplete. At 0.999 all six runs are
incomplete. Several extended searches encounter unavailable polar
incidences near zero in edge-cell quadrature points. The source Cd table
begins at a slightly positive incidence; it is not silently snapped or
extrapolated. The current conservative root scanner requires coverage
at its trial points, so an unavailable trial does not prove that no
covered physical root exists elsewhere.

These results show why changing only the induction cap is not a complete
repair. The full coupled calculation must simultaneously satisfy the
cell balance and the declared input-data coverage. A broader domain can
also expose data gaps earlier in the search.

## Numerical checks and provenance

Failed root searches now retain their sampled residual minimum and maximum.
All incomplete runs still return null performance metrics. The output
records quadrature order, area policy, momentum relation, induction limit,
source inputs and code fingerprints.

An independent adaptive scalar torque integral checks an eight-point
loaded cell: relative difference is about 0.035%, within the declared
0.05% local integration tolerance. Polar-table slope breaks mean fixed
Gauss integration is not exact. A separate momentum-balance replay checks
the same cell. The existing midpoint control reproduces its earlier value.

All 97 tests pass. CAD geometry, source polar files and production
eligibility remain unchanged. No matched external rotor validation,
accepted power curve or unsteady torque-ripple prediction is claimed.

## Next work

Address the source polar's near-zero endpoint policy explicitly and match
the cell formulation and numerical settings to an external reference
case before extending the search further. Root-branch selection and
coupled loading remain unresolved. More iterations, omitted drag or
silently filling polar gaps would not establish validity.

Reproduce into new output directories:

```powershell
python -m aero.run_cell_quadrature_experiment NEW_QUADRATURE_OUTPUT
python -m aero.run_cell_quadrature_experiment NEW_DOMAIN_OUTPUT extension
python -m unittest discover -s tests
```
