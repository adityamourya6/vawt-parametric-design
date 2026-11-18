# Convective/acoustic versus viscous pseudo-time reconstruction

Date: 2026-11-18. Read-only analysis of the saved E387 local-time diagnostic ending at lineage1733. No new CFD is run for this milestone. The underlying flow is unconverged and no aerodynamic coefficient is released.

## Reconstruction and assumptions

Seven pinned SU2 v8.6.0 source excerpts trace centroid/edge dual-face construction, spectral sums, gas normalization, constant-Prandtl defaults and output fields. The calculation supports this static, serial, nonperiodic2D linear tri/quad case with calorically perfect gas and constant Prandtl conductivity. Gamma=1.4, Pr_lam=0.72, Pr_turb=0.9 and viscous-step coefficient K=0.25. Tagged-source correspondence is not independent binary-build equivalence.

Each dual face is the sum of rotated cell-centroid/edge-midpoint segment vectors, consistently directed between node IDs. Boundary nodal normals are summed before using their length. Median-dual nodal areas are reconstructed from triangle patches. All428001 primal edges are manifold and the maximum relative control-volume normal-closure error is2.795e-13. The primal/dual area sum is2825.357851455529.

For each node, Lambda_inv sums abs(mean_velocity dot face_normal) + mean_sound_speed times normal_length over dual faces, with the corresponding nodal boundary terms. Lambda_visc sums [(4/3)(mu+mu_t) + gamma(mu/Pr_lam+mu_t/Pr_turb)]/rho times normal_length_squared, using source-defined edge averages. The candidate steps are dt_conv=CFL*V/Lambda_inv and dt_visc=CFL*0.25*V^2/Lambda_visc; the runtime step is the smaller candidate subject to MAX_DELTA_TIME. The configured/default cap1e6 is nonbinding here.

Under FREESTREAM_VEL_EQ_MACH normalization, primitive rho=gamma*p/T and sound_speed=sqrt(T). These use cached primitive outputs instead of silently combining them with the separately updated conservative density. The maximum difference between primitive-derived and dumped conservative density is1.041e-6 relative; exported Mach consistency differs by at most2.383e-8. Field-stage and ASCII effects remain possible, so runtime agreement is tested rather than assumed.

## Runtime agreement

The declared reconstruction tolerance is1e-5 relative. Across all175775 nodes, median relative time-step error is1.844e-7,99th percentile3.186e-6 and maximum9.828e-6 (0.000983%). Wall-node maximum error is4.067e-7. The selected minimum is therefore reproduced within the declared tolerance everywhere. This validates consistency of the reconstructed minimum for this exported state; unselected internal spectral arrays are not independently exported/measured.

## Which branch is selected?

The reconstruction selects the convective/acoustic candidate at all175775 nodes, including all2354 wall nodes; no node is classified viscous-limited or near a tie within1e-5. The smallest reconstructed dt_visc/dt_conv anywhere is1.15591, a15.59% separation, well above the observed reconstruction discrepancy.

At wall nodes dt_visc/dt_conv ranges1.27606-2.37982, with median1.28005. The acoustic share of Lambda_inv is at least99.9465% on the wall, with median99.999999%. Across the full near-airfoil box its median is98.4450%. Thus the acoustic part dominates the selected spectral branch in this snapshot. This does not mean viscosity is physically unimportant; the viscous candidate at the wall is only modestly larger.

## Decision and limits

The active local-step formula is now identified with strong reconstruction/runtime agreement. This does not prove why the nonlinear force history has not settled: the implicit matrix, spatial coupling, initial state and other numerical effects also govern convergence. Local pseudo-time is not physical time. No convergence criterion is relaxed and no solver setting or polar is promoted.

The result motivates a bounded higher-flow-CFL feasibility test with the same source state, physics and inner targets:10 matched updates at CFL2/20, cap80 and tolerance1e-6 with the existing automatic history guard. Higher flow CFL also changes coupled scalar stepping at fixed factor1. A finite short result alone cannot establish faster time-to-convergence or aerodynamic accuracy; any candidate inner-target miss or invalid endpoint blocks numerical feasibility acceptance.

## Verification and reproduction

Five focused tests pass. Independent square, right-triangle and uniform-grid fixtures verify areas, normal closure, acoustic/advection/viscous sums, winding invariance and switching of the limiting branch. Archived-source/array checks verify the175775-node runtime comparison, source hashes and explicit non-promotion. The diagnostic figure was visually inspected.

Run python -m aero.e387_spectral_reconstruction <new-output-directory>, then python -m tools.plot_e387_spectral <output-directory>. spectral_fields.npz stores reconstructed candidate dt, exported runtime dt, acoustic fraction and relative error in mesh-node order. analysis.json pins these arrays and source identities; source_audit.json archives tagged excerpts. This package is numerical consistency evidence, not physical validation.
