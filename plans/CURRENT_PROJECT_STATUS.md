# Current project status and release sequence

Updated 2026-11-15. This document supersedes the historical NEXT_STEPS_HANDOFF.md for current planning; preserve that untracked file as user work.

Approved evaluator scope: credible section polars -> qualified DMS mean-power evaluation -> demonstrated 3D unsteady wake/torque-history route -> selected CFD verification. AC is deferred by explicit user decision and may be added later if justified. It is not a current release dependency. Ripple objectives require qualified unsteady labels during optimization or a separate refinement search; DMS quasi-steady load variation is not validated dynamic ripple.

## Completed evidence

- Parametric mathematical/native blade generation and ten supported rotor geometries have recorded finite-design geometry checks (CHANGELOG, 2026-11-09 milestones). This does not validate physical performance.
- SI section/frame export, polar identity contracts, force/torque kernels, a development DMS implementation and horizontal-strip adapter exist.
- Straight-fixture QBlade compatibility and azimuthal refinement are documented in output/qblade_refinement/20261111/REPORT.md. Constrained states and model applicability limits remain explicit.
- Rounded-leading-edge-first motion is approved in aero/operating_policy.json. Earlier reports that say approval is pending are historical.
- SU2 runs and restart artifacts exist. E387 results fail the current local convergence screen. No actual-section polar family or CAD performance ranking is qualified.

## Corrections established by source evidence

- At displayed update 50, cap-five average CFL is 25.393 and cap-ten average CFL is 39.993. The old statement that both reached 39.993 was incorrect.
- Both logs display two transition linear iterations at the sampled updates. This establishes a nonbinding transition cap at those samples only; other coupled systems and intermediate iterations were not established.
- The mesh airfoil X extent is not a verified aerodynamic chord. The previously inferred 0.6% chord Reynolds discrepancy is withdrawn pending chord/scaling recovery.
- Existing force/residual screens remain unchanged. Their failure cannot be overridden by software tests or near experimental coefficient values.

## Ordered milestones and acceptance

Progress on 2026-11-15: status repair is committed as 3cf90a8; short fixed-CFL repeat/restart verification as 945b5ae; coupled linear effort as bc6ab98; fixed-step/source audit as 0f968a8; and high-CFL headroom follow-up as 62eaf57. Each was pushed and remote identity verified. The longer resolved continuation is retained under output/su2_linear_effort/20261115/resolved_continuation and FAILS nonlinear acceptance despite zero inner linear target misses. Transition state evolution remains material. Numerical diagnosis is advanced; convergence/physical qualification is not complete. Do not infer that numbered milestone 3 has passed its aerodynamic release gate.

The subsequent 301-update weighted-least-squares gradient sensitivity (output/su2_linear_effort/20261115/gradient_wls) also fails the unchanged history screen while all inner linear solves meet tolerance. Only the gradient option differs from its matched Green-Gauss control. Next localize residual hotspots with an isolated output probe and inspect nearby mesh metrics before another repair hypothesis.

Residual localization is now retained under output/su2_linear_effort/20261115/residual_hotspots: an isolated one-update probe shows about 99.2% of transition-Reynolds squared residual downstream of X=1.2. Exported RMS matches history to ASCII precision. Winding-normalized corner metrics are positive for all input quads; hotspot cells have regular corner geometry. This does not establish mesh independence or near-body convergence. Next measure regional scalar/state evolution and simultaneous force drift to distinguish downstream transport adjustment from a persistent local problem; do not silently relax the global release gate.

The controlled 100-update regional comparison is retained under output/su2_linear_effort/20261115/regional_evolution. Downstream transition RMS falls about 46.6%, its squared-residual centroid shifts from X=8.04 to 18.93, and the maximum changes location farther downstream. Near-airfoil transition states still change about 1.5% and drag changes about 0.254% between endpoints. This supports evolving downstream adjustment but does not establish convergence or a physical cause. Next require a longer regional/force/near-wall stabilization assessment, keeping mesh/domain and physical validation separate.

The 300-update wall/regional assessment is retained under output/su2_linear_effort/20261115/surface_stabilization. Lift passes its local stationarity criterion, but drag/moment and residuals fail. Wall intermittency changes 19.19% in relative L2; near-airfoil transition states change about 3.3%. All inner targets pass. The remaining evolution is not downstream-only; no polar point is released. Next recover/match benchmark contour/chord, coefficient conventions and inflow/transition assumptions, then qualify numerical/mesh/domain behavior separately from experimental agreement and actual-section applicability. Avoid repeating cap/gradient experiments without a new hypothesis.

NASA Table I geometry is now transcribed separately in references/aero/e387_nasa_tm4062/geometry_table1.csv: 30 upper and 27 lower coordinates, with distinct design/measured ordinates and source hashes. Design/measured trailing-edge gaps at the reported station are 0.00166c/0.00245c. The nominal overlay in output/su2_geometry_reference/20261115 is diagnostic only. Next recover the mesh generating geometry or explicitly reconstruct its cap/leading edge before claiming chord/frame matching or rescaling. No CFD setting changed in this reference-recovery step.

The tutorial mesh cap/chord audit is retained under output/su2_mesh_construction/20261115. A nine-segment straight cap gives gap/sample-chord=0.000432889, versus NASA design/measured TE gaps 0.00166c/0.00245c. Sampled nose-to-cap chord=0.994023263; continuous nose and original intended scaling remain unproven. Pinned SU2 source plus boundary-normal replay explains auto force area=0.994034, separate from configured Reynolds/moment lengths=1. No generator was found in the pinned repository's E387 paths. Next construct a separately documented NASA-matched benchmark geometry/reference convention; preserve the tutorial diagnostic. No solver or actual CAD geometry changed.

Separate Table I contour candidates are now in output/e387_reference_contours/20261115: design/measured coordinates with two declared PCHIP parameterizations, preserved knots and finite caps. Geometry and sampling checks pass; no mesh or aerodynamic qualification follows from them. Proposed nominal next mesh: measured/distance at the reported span station, with design/interpolation alternatives retained for sensitivity. Use explicit nominal reference dimensions and keep the tutorial immutable.

The separate measured-reference mesh pilot16 in output/e387_boundary_mesh/20261115 passes geometric/development checks: 252,226 cells, min normalized corner quality 0.2021, first height about 1e-5, sampled wall/curve distance about 2.03e-6 chord. The 801-point contour export had a local linearization error about 1.3e-4 despite its small area error; refined evaluation of the same PCHIP equation corrects this meshing-input limitation. Historical candidates/failed checks and winding-check correction are preserved. Next run a bounded SU2 import probe, then numerical/mesh/domain/inflow/physical qualification. No polar point or actual CAD performance is released.

A pinned one-update SU2 import/startup probe on pilot16 now completes successfully under output/e387_boundary_mesh/20261115/import_probe. Explicit nominal alpha=2.04, chord/area/moment length=1, Tu=0.06% and viscosity ratio=1 are recorded hypotheses, not fully matched tunnel inflow. Wall export agrees with mesh nodes to about 5e-8; startup max y+=1.414 is unconverged. No coefficients are qualified. Next run a bounded fresh convergence block with restart output and complete force/residual/linear/wall observations, then mesh/domain/inflow/physical validation; preserve the old tutorial diagnostic trajectory.

1. Evidence/status repair: correct contradictions, produce machine-readable replay of the CFL observations, inspect the diff and checkpoint only the intended files.
2. Reproducibility: retain the same executable, physical inputs and mesh; document effective settings and transition restart fields. Run duplicate short continuations and a continuous-versus-split comparison with fixed CFL, one thread and matched total update count. Record raw histories, input/output hashes, alignment conventions, field/force differences and numerical tolerances. Restart differences must be characterized before interpreting parameter sensitivity. A failed reproducibility check blocks promotion, not investigation.
3. Numerical diagnosis: select one hypothesis based on that evidence. Record linear iterations/residuals for all relevant systems and CFL in history; compare matched starts, force trends, equation residuals and wall time. A bounded failed experiment may complete an investigation milestone but does not qualify coefficients.
4. Experimental validation: separately match a selected NASA E387 condition, contour/chord, inflow/transition assumptions and coefficient conventions. Quantify mesh/domain sensitivity and compare with measurement uncertainty. Do not calibrate numerical controls to force agreement.
5. Actual sections: demonstrate a credible route over representative shapes and required Reynolds/angle coverage. XFOIL successes at a few angles do not establish separated-flow accuracy. Preserve extrapolation/uncertainty provenance.
6. Rotor evaluators: qualify DMS applicability and demonstrate/qualify the 3D wake route. AC is deferred. Independent-strip mean invariance to spanwise phase cannot justify removing twist parameters.
7. Optimization: release sampling, sensitivity and Bayesian optimization only on eligible data; retain the agreed ten-design final CFD budget, with operating cases counted separately.

## Version control and scope

Commit/push each completed milestone, verify remote identity, and tag major verified baselines. Stage explicit paths only: unrelated tracked deletions and untracked artifacts exist. Do not restore, stage or delete them as part of this work. If environment permissions prevent a checkpoint, report that limitation and retain the prepared evidence. No new aerodynamic or physical validation is claimed by this status repair.
