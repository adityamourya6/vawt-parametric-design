# Local pseudo-time and flow update-limit diagnostic

Date: 2026-11-18. E387 reference benchmark, not the turbine rotor. Two registered three-update probes from identical protected control state1730. The only paired setting difference is MAX_UPDATE_FLOW0.2 versus1.0. Both use flow CFL2, scalar factor1, the same physics, cap80, tolerance1e-6 and identical TIMESTEP/native/wall output requests.

## Source trace and test purpose

Five official tagged SU2 v8.6.0 source files are fetched and checked against pinned full-file hashes. CConfig declares default MAX_UPDATE_FLOW0.2. CEulerSolver forms an under-relaxation factor from predicted density and static-energy changes and applies it to the conservative-variable update. The standard TIMESTEP group exports local flow and SST dt/CFL. It does not directly export flow under-relaxation factors or the LM time step. Tagged-source correspondence is not independent binary-build equivalence.

The test asks whether changing this flow update limit changes the next three updates. It does not assume that small measured updates prove a limiter inactive, or that small local pseudo-time proves a convergence bottleneck.

## Matched test result

Both probes complete three finite history records with zero flow/SST/LM inner-target misses. Native and wall endpoints pass the limited finite/sign checks and match their numbered copies; index2 maps to lineage1733. Initial native copies match the protected1730 state. The paired histories are exactly equal, and native and wall endpoints are byte-identical. Maximum CL/CD/CMz trace differences are all zero. Original source files remain unchanged.

This null result supplies no evidence that increasing this particular update limit helps this bounded trajectory. It does not directly measure under-relaxation factors, establish them universally equal to1, exclude every other limiter/initialization effect, or prove behavior over longer runs. No new limit is promoted.

## Runtime local time-step observations

Quantiles are point statistics of the last diagnostic update, not physical time or area-weighted statistics. Both cases have identical displayed distributions.

| Node set | Minimum local flow dt | Median | Maximum |
|---|---:|---:|---:|
| All nodes |2.686709e-6|2.247531e-4|1.062387|
| Near-airfoil box |2.686709e-6|2.094376e-4|2.801343e-2|
| Upstream |1.780632e-2|9.068484e-1|1.047180|
| Downstream |1.713950e-2|7.202271e-2|1.062387|
| Wall nodes |4.830939e-6|4.974327e-6|5.690351e-6|

Flow CFL is2 at every exported point. Exported SST CFL is2 and SST dt / flow dt is exactly1 throughout this factor1 case. This is runtime evidence for SST stepping only; direct LM dt is not exported by these fields. Exported flow dt extrema agree with the same final history record to within4.0e-7 relative (ASCII precision). The large spatial variation is measured; it does not identify the convective versus viscous limiting term or prove a cause of slow convergence. The implicit solve couples nodes, so these local values are not a simple physical-time-to-steady estimate.

## Saved-state near-wall observations

Six fixed stations (x fractions0.25/0.5/0.75, upper/lower) use topology-selected first off-wall neighbors. Native coordinate maps, mesh identity and earlier1409 station node identities are checked. Normal spacing is about1e-5 reference-length units. Tangential velocity at these nodes ranges from7.34-7.50% of freestream in saved state1409,6.39-6.54% at1730 and6.38-6.53% at1733. Native wall velocity remains zero in the1730/1733 states.

These sparse matched observations document continued near-wall field evolution. They are not full boundary-layer profiles, thickness measurements, physical transient time or proof that the original initialization is incorrect. Earlier and later states include documented restart boundaries.

## Decision and next investigation

The default flow update-limit change does not alter the measured three-step trajectory; prioritize another hypothesis. Next verify or reconstruct the local convective/viscous spectral restrictions and their relationship to near-wall implicit updates before choosing a controlled acceleration/initialization test. Retain the existing force/residual screen and source checkpoints. Current force convergence, physical validation, actual-section polars and optimization labels remain unresolved/unreleased; neither setting nor aerodynamic coefficient is promoted.

## Verification and reproduction

Four focused tests pass: allowed input changes/negative-input rejection, common starts/source hashes and exactness verification, finite/sign checkpoint mapping, runtime dt/CFL consistency and matched-wall/non-promotion checks. The diagnostic figure was visually inspected. Run python -m aero.e387_flow_update_probe prepare <new-root>, then python -m aero.e387_flow_update_probe run <root>. For archived data use its analyze command and python -m tools.plot_e387_flow_update <root>. Raw mesh/VTK copies are ignored and can be reconstructed from pinned compressed archives. These checks establish numerical/provenance consistency, not aerodynamic accuracy.
