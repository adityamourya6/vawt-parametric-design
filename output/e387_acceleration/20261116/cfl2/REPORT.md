# Bounded CFL2 startup-acceleration candidate

## Result

The fixed-CFL2 candidate completes 100 updates from the same saved 301-update state as the cached CFL1 control. All logged inner flow/turbulence/transition residual targets are met, all checkpoint fields are finite and the recorded density/energy/TKE/omega/transition-Re/wall pressure-temperature sign checks pass. This supports a bounded longer numerical investigation, **not promotion as a converged or physically accurate evaluator**.

Only CFL_NUMBER differs between the paired effective configurations. Mesh, executable, initial checkpoint, physical/reference inputs, model, gradients, fluxes, linear cap20 and one thread are unchanged. Cached control input/history hashes and the candidate's copied restart input are verified. The initial minimum/maximum local steps are twice control to ASCII precision. The control is reused; no fresh simultaneous timing benchmark is claimed.

## Comparison and limits

At equal nominal sum(CFL)=100, candidate50 versus control100 endpoint differences are:

| Quantity | Candidate minus control |
|---|---:|
| CL | +0.000093801 |
| CD | +0.000149971 |
| CMz | -0.000214422 |
| Density log10 RMS | -0.0896681 |
| Intermittency log10 RMS | -0.00584078 |
| Transition-Re log10 RMS | -0.000578075 |

The force progression is close at that nominal budget. This supports accelerated advancement per iteration in this short test; it is not equal physical time, a matched checkpoint-field comparison, a speedup at fixed accuracy or agreement with experiment. No candidate50 checkpoint was exported. At equal100 updates, candidate2 has twice the nominal CFL budget and substantial further state change; that alone cannot measure proximity to truth.

Candidate first-ten to last-ten mean changes are -0.07738 log10 units for density, +0.10062 for intermittency and -0.08690 for transition-Re. The full curves are oscillatory; selecting a favorable endpoint does not demonstrate convergence. Endpoint max y+=0.83889 is from an unqualified state. Both 100-sample branches are too short for the existing three100-window acceptance policy, which remains unchanged.

The candidate is retained as a numerical trial only. The positivity checks are limited recorded checks, not a complete proof of physical admissibility or stability over longer runs. All aerodynamic/polar/actual-design eligibility remains false. No mesh, CAD or physical parameter is changed.

## Verification and follow-up

65 focused SU2/E387 tests pass, including nominal-budget indexing, effective option isolation, actual CFL/local-step ratios, cached control/input hashes, complete diagnostic replay, finite endpoint layout and false release flags. The full and nominal-budget figure was inspected. Histories, wall export, native states, immutable inputs and compressed mesh are retained.

After this checkpoint is pushed and verified, run a separate 301-update continuation at fixed CFL2 from this candidate endpoint. That provides enough branch history to apply the original three-window force/residual screen without shortening it. Preserve source states, record full linear/force/residual histories and compare endpoint wall fields. Abort on solver failure/nonfinite states and retain failed evidence. The candidate remains unpromoted until numerical, mesh/domain/inflow and physical qualification pass; a successful process exit is not that qualification. AC is deferred.
