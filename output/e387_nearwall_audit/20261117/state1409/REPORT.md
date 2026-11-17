# E387 saved-state near-wall and force audit

Date: 2026-11-17. Saved unconverged factor-1 control, lineage 1409. No new CFD.

## Inputs and reproducibility

`analysis.json` records hashes for the protected native restart, case, compressed mesh, history, run metadata, wall export and force breakdown. Mesh hash is independently checked after decompression; native checkpoint identity is checked against the preceding comparison. Node mappings are unique and distance-checked. Original files remain unchanged. Run with `python -m aero.e387_nearwall_audit <new-output-directory>` then `python -m tools.plot_e387_nearwall <new-output-directory>`.

`source_audit.json` archives bounded excerpts from SU2 v8.6.0 CFVMFlowSolverBase.inl after complete-file SHA-256 verification. Tagged-source correspondence is not independent binary-build equivalence. The plotting script and two focused unit/data tests are included.

## Methods

For an ordered closed boundary, nodal body-outward normals are the rotated half-chord between neighboring vertices, adjusted for winding. Pressure contributions are -Cp times that normal / reference area. Sum Cartesian components and rotate through the configured incidence for CL and CD; use the configured quarter-reference-length moment origin for CMz. A closed-square analytic test verifies constant-pressure cancellation and linear-pressure force/moment for either winding.

Exported skin-friction vectors are integrated with projected dual-normal areas. Tagged source shows these vectors contain tangential stress, while total viscous force uses full stress traction. Their integrals need not be identical. No normal-traction field is reconstructed here.

Recover q_inf = rho_inf U_inf^2 / 2 and Re = rho_inf U_inf L_Re / mu_inf from the actual nondimensional freestream values and configured normalization. Compare exported molecular viscosity against Sutherland's law. Use mesh-cell adjacency to select fluid neighbors of wall vertices near five x stations on each side. Compute h by normal projection and Cf_est = mu_wall (u_t,off - u_t,wall) / (h q_inf). This is a one-sided estimate, not reconstruction of solver weighted-least-squares gradients.

## Results

- All 2354 native/exported wall velocities are zero.
- rho_inf = 1, U_inf = 0.06, mu_inf = 3e-7, q_inf = 0.0018 recover Re = 200000. Dynamic-pressure force scaling matches recorded history.
- Maximum relative Sutherland viscosity discrepancy: 5.43145e-7.
- Pressure reintegration minus six-decimal printed components: CL -1.91936e-8; CD -1.77562e-7; CMz -4.44275e-7.
- Printed full viscous minus tangential-only integral: CL -2.38848e-6; CD +1.68246e-5; CMz -2.46940e-6. The source distinction, ASCII precision, geometry and storage stage must be respected; this is not proof of a force bug or an exact isolated normal-stress measurement.
- Ten sampled off-wall tangential speeds are 7.33-7.50% of freestream at approximately 1e-5 normal spacing. One-sided Cf estimates closely match exported tangential Cf, as shown in `first_layer.png`. These samples support steep near-wall gradients in the saved state.

## Decision and limits

The checked state is internally consistent in these respects. This does not establish why the coupled solution continues evolving, whether the state is physical, full boundary-layer thickness, discretization accuracy, or benchmark agreement. Wall eddy viscosity alone cannot classify the whole boundary layer. Original convergence gates remain failed or unavailable; qualified coefficients are null and actual-design eligibility remains false. No CAD, section-polar family, DMS or wake model is promoted.

Next trace flow time-step selection and implicit diagonal assembly in tagged source, then declare one bounded matched-start flow-CFL sensitivity if supported. Fixed scalar ratio means changing flow CFL affects coupled scalar steps too. Require finite fields, unchanged physics and targets, guarded inner solves and common-start comparisons; short probes cannot satisfy the three-window aerodynamic release gate.

## Verification

`python -m unittest discover -s tests -p test_e387_nearwall_audit.py -v`: two tests pass, covering analytical quadrature, protected input hashes, mappings, reference quantities and explicit non-promotion. The plotted artifact was visually inspected for labels, traces and scope. These are software/internal-consistency checks, not aerodynamic validation.
