# Pinned SU2 import/startup probe

The selected pilot16 mesh passes the development gate and completes one fresh steady update in the pinned SU2 8.6.0 executable (one thread, exit code zero). SU2 reads 2,354 Airfoil and 96 Farfield segments, completes preprocessing and exports finite force/residual history plus a finite wall field. The 2,354 wall points match the native mesh nodes within 5.01e-8 at ASCII output precision.

This is **software import and startup evidence only**. The force values from that first update are initialization diagnostics, not performance predictions. The startup maximum y+ is 1.413708; it does not establish converged wall resolution and must be reassessed during a resolved solution. No polar, physical-validation or actual-design eligibility flag is enabled.

## Explicit settings and limits

The fresh probe retains SST V1994m with LM, Re=200,000 and Mach=0.06. It sets alpha=2.04 degrees, nominal chord/Reynolds length=1, force area per unit span=1, moment reference length=1 and nominal quarter-chord origin=(0.25,0). CFL=1 is fixed; the linear cap is 20 and gradients use WLS. The exact template hash, changes, case, executable/mesh identities and histories are retained.

Tu=0.0006 (0.06%) and turbulent-to-laminar viscosity ratio=1 are **explicit nominal hypotheses**, not proof of matched incident tunnel turbulence. Their decay toward the airfoil, disturbance/transition assumptions and sensitivity remain to be assessed. The solver scales dimensional density to the configured Re, Mach, chord and nominal temperature. Matching the actual tunnel pressure or every experimental condition is not claimed. Moment sign conventions also remain unqualified.

SU2 routinely reorients the boundary LINE elements during preprocessing. This is separate from volume-cell geometry. Its two logged warnings concern an inapplicable two-port pressure-drop diagnostic and inactive physical-time convergence monitoring for this steady probe; they are retained rather than described as a warning-free run.

## Verification

49 focused SU2/E387 checks pass. New checks reject an ineligible mesh before launching the solver, replay the import configuration and mesh/config/surface hashes, require the successful version banner and one finite history record, compare wall export coordinates, and retain false aerodynamic/physical eligibility. The selected mesh was previously checkpointed and its remote identity verified before this probe.

## Next step

Run a bounded fresh convergence block with saved restart output and complete force/flow/transition/linear histories. The import-only run intentionally has no restart checkpoint. Inspect force stationarity, equation residuals, near-wall transition evolution and solved y+; passing a block execution is not passing convergence. Keep the established history screen unchanged and document any scientifically justified new acceptance policy separately. Then perform mesh/domain/geometry and inflow sensitivities, reconcile measured coefficient conventions/uncertainty, and assess suitability for actual-section polars. No DMS optimization dataset or torque-ripple labels are released here. AC remains deferred.
