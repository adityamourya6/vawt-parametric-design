# Current project status and release sequence

Updated 2026-11-19. This document supersedes the historical NEXT_STEPS_HANDOFF.md for current planning; preserve that untracked file as user work.

Approved evaluator scope: credible section polars -> qualified DMS mean-power evaluation -> demonstrated 3D unsteady wake/torque-history route -> selected CFD verification. AC is deferred by explicit user decision and may be added later if justified. It is not a current release dependency. Ripple objectives require qualified unsteady labels during optimization or a separate refinement search; DMS quasi-steady load variation is not validated dynamic ripple.

## Corrected 3D model predicts little or no power; polar route is the deciding uncertainty - 2026-11-20

- **Corrected 3D helical QBlade retest:** numerically stable, but fails F4 (circulation cap). Cp is negative at every TSR with the hybrid polars.
- **Information sweeps:** wind 4–10 m/s, TSR 0.5–2.0 and solidity 0.35–1.1. The hybrid polar gives negative Cp everywhere. The XFOIL-only polar gives at most about +0.05. Lowering solidity does not help, so in this model the limit is low-Reynolds section drag and stall.
- **Ordering test fast routes:** the design ranking flips with the polar choice. The SU2 reference runs after the main study.
- **Open:** measured NACA 0018 polars at Re 3e4–1.6e5 are identified (`plans/LOW_RE_POLAR_SOURCES.md`, download pending approval). The design-space change is held until SU2 reports. No CAD or bounds have changed.

## Wrapped-blade finding, unwrapped-polar route and SU2 comparison in progress - 2026-11-20

- **Operating conditions approved:** 6 m/s design, 4–10 m/s evaluation, current CAD size (`aero/operating_conditions.json`). Blade chord Reynolds number is about 3e4 to 2e5.
- **The recovered sections are conformally wrapped:** the camber line lies 0.125–0.128 m from the axis, so the ~9% camber and the 12.8° chord angle are one geometric feature. The helical QBlade feasibility test used a symmetric stand-in polar with 12.8° twist, which misrepresents this.
- **Conformal unwrapping** gives a near-symmetric equivalent foil (camber about ±1.5%, residual chord angle −0.4° to −1.3°) on which XFOIL converges far better. A fixed recipe and its QBlade check against SU2 on the real section are preregistered (`output/profile_polars/20261120/PREREGISTRATION.md`).
- **SU2 2D vs QBlade comparison** (`d5323b8`, amendments A and B): running. Amendment B, prompted by an independent review, makes failed numerics give an inconclusive verdict, tightens completion checks and adds an inner-iteration gate.
- **Before optimisation:** the chosen evaluator must preserve the ordering of several actual helical designs at the operating Reynolds number.

## QBlade places the helical geometry correctly - 2026-11-20

Preregistered check (6e7e921) using QBlade's kinematic panel outputs. Runs anchored at the QC, LE and TE all put the evaluation point on the CAD quarter-chord line within 0.33 mm and 0.42 degrees over the full 122-degree wrap. This confirms that QBlade twist is LE-outward about the tangent at the pitch axis. A phase-wrap bug in the first evaluation was fixed with unchanged gates. The earlier feasibility failure is therefore not an input-mapping error but lifting-line model behaviour at c/R about 0.8. Next is an independent physics check at this chord/radius or a design-space decision. See output/helical_qblade/20261120/geometry_check/REPORT.md.

## Helical rotor fails the preregistered QBlade feasibility test - 2026-11-20

The accepted doe1105base helical rotor (17 stations, c/R ≈ 0.8, Nc/R ≈ 2.2) was run in QBlade LLFVW + OYE with a NACA0021 surrogate polar and a provisional 6 m/s wind (preregistered e588ce9). It fails two gates: the TSR 3 window drift is -0.154, and the 40-panel change at the peak is 0.021 against a 0.02 limit. Cp peaks at 0.134 at TSR 1.5 and is strongly negative above TSR 2. Flipping the twist sign is catastrophic, so pitch representation at this chord/radius dominates the result. The route cannot yet rank helical designs. Next: verify QBlade's blade geometry against CAD, then an independent CFD or measured check at c/R ≈ 0.8, before polar work. See output/helical_qblade/20261120/REPORT.md.

## QBlade free-vortex route passes the preregistered lower-Re check - 2026-11-20

At 0.6 m/s (Re_c ≈ 1.7e5) and 24 revolutions, every preregistered gate passes (bef3305) with no amendment. The predicted peak is at TSR 1.9 with Cp 0.279, against a measured 0.237 at TSR 2.0. The peak falls by 0.029 from 1.0 m/s, against a measured fall of 0.025. Bias is the same as at 1.0 m/s: about -0.04 below the peak and +0.05 to +0.09 above. The route is provisionally adequate for ranking straight high-solidity rotors across Re_c 1.7e5 to 2.8e5. This is not validation of the helical CAD rotor. See output/rotor_validation/20261120/qblade_llfvw_u0p6/REPORT.md.

## QBlade free-vortex route reproduces the measured UNH-RVAT peak - 2026-11-20

Preregistered test (d9ba7c1): QBlade CE lifting-line free vortex wake with OYE dynamic stall, blade-only, NACA0021 polar, at 1.0 m/s. It places the Cp peak at the measured TSR 1.9 with Cp 0.301 against a measured 0.262, inside the declared strut-loss allowance. It passes the location, level, shape and resolution gates. The preregistered verdict is FAIL because TSR 2.2 had not settled within 12 revolutions (window change -0.0115 > 0.01). A labelled post-hoc 24-revolution rerun passes every gate value. Without dynamic stall the peak collapses to 0.16. This is the first evaluator to pass a rotor-level measured comparison. It is not validation of the helical CAD rotor. Next: a preregistered lower-Re check, then helical-rotor feasibility in QBlade. See output/rotor_validation/20261120/qblade_llfvw/REPORT.md.

## Rotor-level DMS check fails against measured UNH-RVAT data - 2026-11-20

On branch experiment/rotor-evaluator-validation, the unchanged straight DMS with the existing NACA0021 full-angle polar was compared with measured UNH-RVAT Cp-TSR curves (five tow speeds, CC BY 4.0, no fitting). It converges at no more than 7 of 25 points per speed. At the measured peak it predicts Cp 0.07-0.10 against 0.26-0.27. The DMS is not qualified for high-solidity rotors, and the helical design (Nc/R about 2) is more solid. Rotor-level evaluator qualification against measured data is now the critical path, independent of E387 convergence. See output/rotor_validation/20261120/REPORT.md.

## Extracted Ansys Student media verified - 2026-11-20

All 459 extracted files matched the archive by length and CRC-32. Windows validated the publisher signature on setup.exe. The only mounted local disk has under 7 GB free against the published 50 GB Student requirement. Native Fluent import awaits a working installation. See output/e387_fan_gradation/20261120/fluent_readiness/EXTRACTED_MEDIA.md.

## Native Fluent mesh-check journal prepared - 2026-11-20

The 2026 R1 journal imports the verified legacy mesh in 2D solver mode, requests mesh counts, zones and the native check, and records a transcript. Input identity and command sequence checked. No Fluent launcher was found in inspected locations. Native import and CFD remain blocked on a working installation. See output/e387_fan_gradation/20261120/fluent_mesh/EXPORT.md.

## Independent Fluent-format mesh reconstruction verified - 2026-11-20

VTK 9.6.2 rebuilt every oriented cell of the E387 transfer mesh. The full-precision serialized coordinates and the exact membership of both boundary zones match the SU2 source. The readback uses float32 and preserves positive cell areas; see output/e387_fan_gradation/20261120/fluent_mesh/readback.json. Native Fluent import and flow validation remain pending.

## Fluent mesh exported from the verified E387 grid - 2026-11-20

The deterministic face-based export retains the original 175775 nodes, 252226 cells and two boundary markers. All 428001 serialized face records passed range and neighbor-count checks. Native Fluent import and independent cell reconstruction remain outstanding. See output/e387_fan_gradation/20261120/fluent_mesh/EXPORT.md.

## Independent Fluent section benchmark readiness checked - 2026-11-20

The 2026 R1 Student installer is present, but the inspected ANSYS program tree contains no Fluent launcher. The v241 Fluent folder contains only two web assets. C: had 32.33 GB free; Ansys lists 50 GB for Student. Prepared the hash-checked original E387 mesh/configuration mapping, verified reference Reynolds number 199999.27 from printed dimensional quantities, and identified the matching NASA reference row. No Fluent run or cross-solver validation occurred. See output/e387_fan_gradation/20261120/fluent_readiness/REPORT.md.

## First-order flow reconstruction fails the short suppression test - 2026-11-20

One new ten-update SU2 case from native602 passed all six integrity checks but failed the preregistered combined drag-oscillation screen. Sign reversals fell from eight to two; the fitted peak-to-peak term grew during a large operator-switch transient. Printed pressure explains 99.84% of the paired endpoint drag difference. Retain second-order flow reconstruction. See output/e387_fan_gradation/20261120/flow_reconstruction/REPORT.md.

## Later E387 drag budget confirms continuing shear drift - 2026-11-20

On the archived original-mesh CFL200 continuation, updates 502 to 602 give delta CD -0.00480277: wall shear -0.00486595, pressure +0.00006341 and remainder -0.00000023. Pressure reverses direction between the two 50-update halves; cancellation explains its small signed total. Verified six wall snapshots, endpoint and telescoping intervals. Coefficients remain unqualified. See output/e387_fan_gradation/20261120/developed_drag/REPORT.md.

## First-layer velocity tracks the early shear drift - 2026-11-20

Across ten original-mesh stations on both surfaces, the near-wall tangential speed and exported skin friction decrease at each saved state from update 201 to 251 to 301. Endpoint wall viscosity changes by less than 0.01% at each sample. The final 5% chord contributes 5.05% of absolute nodal shear drag change. Report and checked native/wall identities are in output/e387_fan_gradation/20261120/first_layer_drift. This accounts for early numerical evolution only.

## Slow E387 drag drift traced to wall shear - 2026-11-20

Across updates 201 to 301, integrated tangential skin friction accounts for about 94% of the signed drag decline on both the original and fixed-exterior meshes. Twelve archived wall snapshots and both endpoint force reports were checked. The previous trailing-edge pressure finding describes a shorter oscillation. See output/e387_fan_gradation/20261120/slow_drag_accounting/REPORT.md. Section coefficients remain unqualified.

## Original-mesh inner-tolerance comparison completed - 2026-11-20

Tightening the common linear tolerance from 1e-6 to 1e-8 had negligible impact over ten original-mesh updates from native301. Maximum paired lift and drag coefficient differences were 1.232e-7 and 1.992e-8; the moment difference was 9.459e-8. All controls, endpoint and target checks passed. Keep the original mesh and tolerance. The cause of the remaining nonlinear drift is unresolved; section coefficients remain unqualified.

## Registered inner-tolerance sensitivity on the original mesh - 2026-11-20

The controlled trailing-edge edit did not bring forces close to stationarity. Use the original native301, mesh and matched ten-update control for a one-option test of linear tolerance 1e-6 versus 1e-8. Compare force differences against the control's observed ten-record drift. Two comparison tests pass.

## Controlled trailing-edge flow comparison

Fixed-exterior E387 SU2 case completed 301/301 updates in 31.8 minutes. All run integrity checks passed: True. Steady numerical screen passed: False. Final 100-update spans for lift, drag and moment: 11.691%, 23.948%, 5.210%. See output/e387_fan_gradation/20261119/fixed_exterior/continuous301/REPORT.md. No aerodynamic coefficients released.

## Fixed-exterior mesh startup passed - 2026-11-19

Three SU2 updates passed all inner targets and endpoint checks on the verified local patch. Registered the matching 301-update freestream test with identical original solver settings.

## Fixed-exterior E387 mesh verified - 2026-11-19

Repositioned 36 vertices inside a closed 671-cell cavity. Verified the 251555 exterior cells and all connectivity on the serialized mesh. Peak area ratio fell from 11.5113 to 3.8500. Two geometry tests passed and the rebuilt archive matched byte for byte. See output/e387_fan_gradation/20261119/fixed_exterior.

## Fan-gradation experiment closed - 2026-11-19

The revised grid passed the geometry and startup checks. The matched 301-update steady comparison failed, and a paired residual export localized the new dominant density error downstream. A direct existing-edge splice that keeps the entire revised scoring window would include 134928 donor cells and all seven cells at the downstream peak. Keep the original reference and withhold section coefficients. A new localized remeshing experiment needs a cavity with a prescribed, verified identical exterior. See triangle_patch/paired_maps302/REPORT.md under output/e387_fan_gradation/20261119/fan7_vs28.

## Revised mesh failure localized downstream - 2026-11-19

Matched diagnostic updates from both verified 301 endpoints place 99.99997% of revised raw squared density residual beyond x/chord=1.2, compared with 26.96% originally. Peak density and intermittency coincide at (6.82205, 0.74117). Do not promote this mesh. A clean causal comparison requires a common downstream mesh. Check whether existing triangles provide a closed matching interface on the two saved meshes before considering a new meshing strategy.

## Matched continuous E387 mesh test - 2026-11-19

E387 patched-mesh comparison completed 301/301 updates in 19.9 minutes. Numerical screen did not pass. Physical validation remains open. Retain the measured negative or incomplete result. Review the force and residual histories before selecting a different recovery hypothesis. See output/e387_fan_gradation/20261119/fan7_vs28/triangle_patch/continuous301/REPORT.md.

## E387 mesh passed the matched SU2 startup test - 2026-11-19

Three fresh updates, zero inner misses, identical configuration, finite endpoint and matching copies. Next use the registered matched 301-update fresh-start comparison for steady-history evidence. Prior reference took 31.4 minutes; candidate timing is uncertain.

## Geometry-screened fan patch available - 2026-11-19

Three interior vertices moved. Window peak 3.9500 versus 11.5113 original, all 37 affected edges pass and whole-mesh quality checks pass. Ready for the registered three-update common-freestream SU2 startup comparison only. The protected original steady solution still fails convergence.

## Local triangle repositioning feasibility - 2026-11-19

Moving one interior apex can reduce its local peak to 4 but leaves other window edges above 6. Registered a bounded multi-vertex geometry-only experiment in fan7_vs28/patch_protocol.md. No CFD or source mesh edits.

## Remaining fan28 interfaces identified - 2026-11-19

All quadrilateral pairs in the window now pass the area-ratio limit. Nine quad-triangle and two triangle-triangle edges exceed 4. The worst pair contains a small triangle attached to a larger boundary-layer quad. Use fixed-quadrilateral interior triangle repositioning as the next bounded geometry feasibility test. No other fan-count sweep or flow test is justified by this audit.

## Fan28 geometry test completed - 2026-11-19

The peak adjacent-area ratio decreased 41.0%, from 11.5113 to 6.7939. It misses both registered thresholds. Boundaries and topology pass, but minimum corner quality declined to 0.10258. No CFD on fan28. Next identify which cells form the remaining interface jump using the archived pair. See output/e387_fan_gradation/20261119/fan7_vs28/REPORT.md.

## Fan7 control replay and amended geometry comparison - 2026-11-19

The raw control SHA differs. The one-to-one mapping recovers all 252226 oriented cells and all 2450 directed boundary edges. Of 175775 nodes, 96555 changed ID and eight differ by roundoff (maximum 2.23e-16 chord). Before fan28, registered a geometry-only equivalence criterion. The original SHA failure and mesh files are preserved.

## Registered fan-gradation geometry experiment - 2026-11-19

On separate experiment/e387-fan-gradation branch, prepared output/e387_fan_gradation/20261119/fan7_vs28. Mesh-source audit confirms the active generator exactly matched the archived pilot16 code before this parameter extension; pinned mesher binaries/contour and original mesh are preserved. Original .005-thick boundary layer has coarse fan quads adjoining much smaller body-layer quads near density hotspots. No causal claim.

Expose fan resolution with default7 unchanged. Require exact fan7 SU2 mesh SHA replay before one fan28 candidate, with all other original settings fixed. Candidate must preserve Airfoil/Farfield nodes one-to-one within1e-12, pass topology and min corner>=.1/first height<=1.05e-5/nodes<=400000, and halve maximum shared-edge area ratio in fixed upper-fan box while bringing it<=4. These are geometry-development screens, not CFD accuracy. Two serial build subprocesses bounded180 seconds each, no fan sweep or CFD. Three analytic/parameter/boundary tests pass. No native CAD or accepted mesh overwritten; outer triangulation can also change.

## Completed wall-force localization with recovered snapshot coverage - 2026-11-19

Completed output/e387_wall_force_replay/20261119/replay5 after remote-verified registrationaf07229. Five unchanged native602 CFL20 updates reproduce the cached history exactly, four consecutive snapshots1-4 (lineages604-607) pass finite/sign checks, and all original native/wall snapshots1-3 are byte-identical. Original replay4 coverage remainsfailed and unchanged. Zero inner misses, preserved inputs and exact endpoint files verified. Pressure and total printed-force agreement pass1e-6 (max2.121e-7 and3.658e-7). Four tests pass; force_components.png inspected; workers finished.

Across three increments, pressure contributes97.12/101.72/96.01% of signed total drag change; tangential Cf drifts smoothly. Final5% chord contains97.8979/95.5764/96.9777% of absolute nodal pressure-drag-contribution changes. Percentages are not physical errors; signed contributions cancel. Total-minus-pressure-minus-Cf remainder is not independently measured normal traction. This localizes dominant drag alternation to trailing-edge pressure and overlaps earlier residual/mesh-transition observations without proving cause or a hotspot density time series.

Next bounded discriminator: flow-reconstruction sensitivity, then controlled local mesh-gradation if justified. Lower-order damping is diagnostic only, not an acceptable production/accuracy replacement. No physical frequency, convergence, root cause or label released; original second-order reference and acceptance gates remain unchanged. AC deferred. See replay5/REPORT.md.

## Completed developed-state CFL discriminator - 2026-11-19

Completed output/e387_developed_cfl/20261119/matched10 after remote-verified registration77ee521. One new CFL20 ten-update branch against immutable cached CFL200 common-native602 control; spatial operator/physics/mesh/targets unchanged. Feasibility passes: zero inner misses, finite/sign native612, exact input/endpoints, fixed20 and first dt ratios.1. All sources protected; five tests pass and figure inspected; worker finished.

Density final-three mean logRMS improves by.342708, but gamma worsens by.263477 (fails+.10 safeguard) and transition-Re by.069409. Registered amplitude ratios14.61895 density and1.16613 CD fail<=.5; density projection is contaminated by curved monotone startup, not evidence of a larger oscillation. Post-run increment check: density reversals0/8 candidate versus8/8 control; drag8/8 in both. Preserve the failed screen and no-promotion outcome. Lower global CFL reduces scalar steps too (wall flow/scalar CFL20/20 versus200/200), so this was not flow-only. No original convergence/physical gate passed or label released.

Next replay four unchanged CFL20 updates with per-update wall outputs and exact cached-prefix history verification. Reintegration and tagged traction/source checks must separate pressure/tangential-Cf/remainder contributions before another tuning experiment. This is output-only diagnosis, not automatic continuation or production promotion. AC stays deferred.

## Completed trailing-edge geometry and temporal audit - 2026-11-19

Completed output/e387_trailing_edge_audit/20261119/end602 using saved inputs only. Three analytic/geometry/provenance tests pass; temporal_scales.png inspected; protected inputs unchanged. The uninterrupted last10 contains an alternating component: density/CD account for94.79/99.88% of linear-detrended variation but only13.77/54.06% of total variation. Across the last100 their total-variation shares fall to.3066/.1723%; nonlinear slow drift dominates. The zigzag predates the restart and is not a physical-time frequency. A time series at the spatial hotspot itself is unavailable.

Geometry-only stencils reveal edge-adjacent cell-area ratios up to11.5113 at several top density-residual nodes, despite positive corner metrics. Maximum residual node itself has a ratio1.2126. This motivates mesh-gradation/reconstruction investigation but does not prove cause or mesh adequacy. Next prospective discriminator: common-native602 fixed CFL20/200 ten-update damping comparison with identical spatial operator, zero inner misses and preregistered amplitude/residual safeguards. A damping result cannot establish faster convergence or remove the longer slow drift. No automatic long extension, label or production promotion; AC remains deferred.

## Completed paired scalar-limiter probe - 2026-11-19

Completed output/e387_scalar_limiter/20261119/matched10 after remote-verified registrationcc08311. Serial common-native602 NONE/VENKATAKRISHNAN branches each finish ten updates to612 at unchanged flow/physics/mesh/CFL200/cap200/target1e-6. Both pass finite/sign, fixed-CFL, zero-inner-miss, exact native starts, protected evidence and base/numbered endpoint checks. First control record exactly replays the earlier isolated export. Only paired config difference is SLOPE_LIMITER_TURB, which affects both SST and LM. Four focused tests pass and the six-panel figure was inspected; all workers finished.

Prospective progress screen FAILS. Candidate-minus-control final-three mean logRMS is-4.4833e-7 density,+.595214638 intermittency,+.465354844 transition-Re. Required transition benefit was<=-.20 with other fields<=+.05. Density/force histories remain nearly coincident; neither branch supplies the300 records needed for the original stationarity screen. Changed scalar operators mean residual differences are not physical-error estimates or equal-accuracy speed comparisons. Candidate_warrants_further_test and candidate_promoted remainfalse. No setting, coefficient, polar or optimizer label released.

Keep NONE and close this short probe without automatic extension. The scalar limiter did not demonstrate the registered benefit at this state/budget; it is not globally disproven. Next investigate trailing-edge flow residual and alternating density/force evolution against local reconstruction/mesh geometry with a bounded discriminator before another solve. Steady pseudo-time alternation does not establish physical unsteadiness. Reference convergence remains unresolved and all physical/actual-section/DMS/wake/rotor release gates remain downstream; AC stays deferred. See matched10/REPORT.md.

## Completed hotspot transport audit - 2026-11-19

Read-only audit completed in output/e387_hotspot_transport/20261119/end602. Native input and exported fields are mapped to mesh order; all nine input hashes and original endpoint hashes are preserved. Four tagged source identities trace LM clipping, ghost boundary states, shared SST/LM settings and reconstruction. Two focused audit tests plus the prior four extraction tests pass. No new solve or label release.

No output node violates LM implementation bounds; two gamma values above1 are within the code upper bound5. Largest transition-Re hotspot is an interior node with11.3020% maximum adjacent endpoint contrast and local pseudo-step70.19951; this does not prove a face overshoot, bad boundary condition or source/transport mechanism. Current second-order scalar transport has no limiter. Next preregister a paired NONE/VENKATAKRISHNAN scalar-limiter probe from the identical protected native602 state. This changes SST and LM reconstruction together, not LM alone. Limit each branch to ten updates with unchanged physics/flow/CFL200/linear settings, zero inner misses, finite/sign checks and prospective progress screens; no short-probe convergence or physical-performance claim.

## Completed CFL200 endpoint residual localization - 2026-11-19

Completed output/e387_cfl200_residuals/20261119/end602: one isolated diagnostic update from protected lineage602 to probe603, unchanged CFL200/cap200/target1e-6 and physics/numerics, zero inner misses and unchanged original source hashes. All175775 nodes map uniquely within6.845e-6 chord; density/intermittency/transition-Re exported raw point logRMS match their own probe history within8.50e-9 versus registered1e-6. Four focused configuration/norm/archive tests pass; all three figures were visually inspected. Compressed volume, surface, native input and diagnostic arrays are retained with provenance receipts. Stored residual and updated-solution stages may differ; this additional update is not read-only endpoint extraction.

Raw squared residual concentration: density99.3446% near airfoil, intermittency78.4653% downstream and transition-Re96.3957% downstream. Exploratory trailing-edge box contains99.3078% of density squared residual; ten nodes contribute83.1715%. Its maximum at(1.002040,.005397794) is off-wall with positive incident corner metrics, which do not establish mesh adequacy or cause. Transition-Re downstream concentration includes66.9772% outside abs(y)<1, so it is not exclusively a narrow-wake hotspot. Area-weighted residual-per-area diagnostics shift near-airfoil shares to99.9999983/99.8654/92.7784%; these do not replace raw convergence gates or estimate physical error. See end602/REPORT.md and analysis.json.

Localization is verified, root cause and convergence remain unresolved. No coefficients, actual-section polar, optimizer labels or production changes released. Next audit trailing-edge flow/discretization and downstream transition transport from retained fields/tagged source, then register a bounded single-hypothesis recovery test with unchanged original gates. No blind longer continuation or CFL increase follows from a spatial snapshot. DMS/wake/physical/rotor gates remain downstream; AC remains deferred.

## Completed continuous CFL200 stationarity study - 2026-11-19

Completed output/e387_high_cfl_long/20261119/continuous301:301 uninterrupted updates from the original protected fresh301 state to lineage602, fixed CFL200/cap200/LU_SGS/target1e-6 and unchanged physics/mesh/flux. Exact pilot10 replay, consecutive counters, zero flow/SST/LM inner-target misses, fixed CFL, six finite/sign native/wall snapshots, matching final base/numbered files and unchanged source/pilot hashes are verified. All frozen checkpoint histories and the pilot receipt match final continuous prefixes. Six configuration/guard/checkpoint/archive tests pass and all three figures were inspected. A verifier-only pilot-receipt discovery bug was fixed with regression coverage; the solver was never restarted. All workers finished; actual wall time4331.73 seconds (72.20 minutes), below the three-hour bound.

The original stationarity screen FAILS every force and residual criterion. Final100 CL/CD/CMz spans5.9653/22.1976/10.2222% versus0.1%; maximum successive mean changes8.4806/125.2355/21.1292%. Worst final100 density/LM1/LM2 logRMS-7.894740/-5.975837/-1.454196 versus-13/-6/-6. Flow linear work68-87 remains below cap200 with all targets met. Final100 wall Cp/Cf/intermittency changes6.2549/20.1658/20.2371%. No setting, coefficient, polar or optimizer label promoted. Nonmonotonic pseudo-iteration forces are not physical-time unsteadiness or qualified averages. See continuous301/REPORT.md and analysis.json.

This closes the declared study; no automatic extension, higher CFL or relaxed gate. Next localize endpoint density/transition residuals using an isolated export probe, reconcile exported norms with its own history and preserve the original native state before choosing a further recovery mechanism. Spatial dominance is diagnostic, not a root-cause proof. The reference convergence route remains unresolved; physical/actual-section/DMS/wake/rotor gates remain downstream and AC remains deferred.

## Completed high-CFL headroom check - 2026-11-19

Completed output/e387_high_cfl_probe/20261119/matched10: both common-start CFL20/200 ten-update branches at common cap200 pass registered numerical feasibility with zero flow/SST/LM target misses, fixed CFL, finite/sign lineage311 endpoints, final base/numbered identities and preserved inputs. The cap200 CFL20 control exactly reproduces all ten prior cap80 records. Initial Min/Max DT ratios are10 within1e-8 relative. Sole paired setting change is CFL_NUMBER; tolerance1e-6, LU_SGS, mesh/physics/flux/scalar factor1 unchanged. Flow linear ranges49 versus82-87 remain below200. Four focused tests pass; both figures inspected; all workers finished. Evidence: matched10/REPORT.md and analysis.json.

CFL200 produces larger force/field evolution but higher final-five density/transition residual means (-8.50499/-1.53407 transition-Re versus control-9.00488/-2.25798). Smaller transient CD is not an optimization gain. Times114.09/197.42 seconds are one serial pair, not a convergence-speedup measurement. This is a positive short-feasibility gate, not convergence, a root cause or physical validation. No setting, coefficient or polar/optimizer label promoted. Tagged step/diagonal/FGMRES/adaptive-option source paths are retained, with actual adaptive control disabled.

Next, if proceeding, predeclare one continuous CFL200 study from the same301 native input with exact ten-record replay, late native/wall snapshots, zero inner misses and the original three100-window force/density/transition screen. Do not append the pilot if claiming uninterrupted history. A301-update cost estimate from this short batch is about99 minutes, with changing effort/load and no predicted time to convergence. Set the operational budget before execution; no indefinite extension or comparative-speedup claim without matched evidence. Physical and actual-section/DMS/wake/rotor gates remain downstream; AC stays deferred.

## Completed repeated ILU timing verification - 2026-11-19

Completed output/e387_ilu_repeats/20261119/alternating3: all six ten-update common-start runs and three numerical comparisons pass, with exact full prior histories, zero flow/SST/LM inner-target misses, fixed CFL20, finite/sign lineage311 endpoints, final file identities and preserved source/prior hashes. Orders AB/BA/AB are strictly serial and partially counterbalanced; two LU-first and one ILU-first are not exact order balance. Six focused policy/archive tests pass and the timing figure was inspected.

Times LU_SGS/ILU0 are67.1418/55.2543s,66.5030/55.2016s and66.2185/54.8509s. ILU is faster in each pair; median paired reduction17.1668% FAILS the prospective20% materiality gate. Counts remain490 versus514, descriptive only. This reproduces an observed smaller short-run benefit than the earlier23.48% single pair, without a universal speedup/confidence claim. Background host activity was not isolated. No threshold revision, production setting, coefficient or optimization label promoted. Earlier joint-screen failure stays unchanged. Report: alternating3/REPORT.md.

This completes the planned timing check; no more repetitions or long-run extension are automatically scheduled. Reference outer force/residual convergence remains the blocker. Any next experiment needs a specific source-supported nonlinear recovery mechanism, bounded budget and unchanged original acceptance. Cheaper updates alone do not qualify the reference or actual-section polars. DMS/wake/physical/rotor release gates remain downstream; AC remains deferred. All study workers have finished.

## Completed implicit preconditioner diagnostic - 2026-11-18

Completed output/e387_ilu_probe/20261118/matched10: serial LU_SGS/ILU0 ten-update cases from identical protected fresh301 state, differing only in LINEAR_SOLVER_PREC. All physical/flux/CFL20/FGMRES/target1e-6/cap80 settings remain unchanged. Both pass finite/sign, zero-inner-miss, common-input, fixed-CFL and exact base/numbered endpoint checks at lineage311. Paired force max difference2.451e-7, largest native relativeL2 difference2.335e-7 and wall Cp/Cf relativeL2 differences2.565e-7/2.602e-8 pass the registered short-trajectory consistency screens. Four focused tests pass; figure inspected; source hashes preserved.

Flow iteration totals are490 LU_SGS versus514 ILU0 (4.898% more). Single-pass process wall time is93.953/71.892 seconds (ILU23.481% lower), including import/output. The registered joint20%-fewer-iterations AND20%-lower-time candidate screen FAILS; promising_efficiency_candidate remainsfalse, no production setting or labels promoted. Different preconditioners have different cost per iteration. The one ordered serial pair does not establish repeatable speedup, a causal cost benefit or outer convergence. Three tagged source identities/excerpts are retained; see matched10/REPORT.md.

Next, if validating this timing observation, preregister repeated order-balanced serial runs from the same protected input with wall time as the direct cost outcome, unchanged feasibility/consistency gates and iteration count reported descriptively. Keep this completed joint-screen failure unchanged; any revised timing criterion is prospective. The reference outer-convergence route remains unresolved, with actual-section polar/DMS/wake/physical-validation release gates unchanged and AC deferred.

## Completed continuous freestream test - 2026-11-18

Completed output/e387_fresh_convergence/20261118/continuous301:301 uninterrupted fresh freestream updates at unchanged CFL20/cap80 settings. Exact first-three-record pilot replay, no native input or offset, consecutive counters, fixed CFL20, zero flow/SST/LM inner-target misses, six finite/sign native/wall checkpoints, earlier snapshot identities, final base/numbered identity and protected pilot/warm hashes all verified. Frozen checkpoint histories51/101/151/201/251/301 are retained. Four focused configuration/archive tests pass and both full/late-window figures were inspected. All workers have finished; the registered budget was not extended.

The fresh case FAILS every force-stationarity criterion and density/transition criteria. Final100 CL/CD/CMz spans are11.765/23.931/5.375%, against0.1%; worst density/transition logRMS are-8.964125/-2.053505 against-13/-6. Final100 wall Cp/Cf/intermittency changes are15.815/22.478/19.973%. Flow inner iterations44-72 stay below80; process wall time1886.44 seconds. Archived warm301 also fails; different starts and its overlapping execution preclude a common-state speedup or independent accuracy claim. No setting, coefficient, polar or optimizer label is promoted. See continuous301/REPORT.md and analysis.json.

This closes the planned initial-state comparison: fresh startup is feasible but is not shown to resolve convergence within301 updates. No root cause, physical unsteadiness, multiple steady solutions or eventual impossibility is established. Before another long run, define a specific source-supported numerical recovery hypothesis, bounded test and unchanged acceptance using retained endpoints. No automatic extension. Physical matching/mesh/domain/experimental validation and actual-section polars/DMS/wake/rotor verification remain downstream; AC remains deferred.

## Fresh/warm initialization feasibility - 2026-11-18

Completed output/e387_initialization_probe/20261118/fresh_warm3: two three-update cases at identical current CFL20 settings, differing only in RESTART_SOL. Fresh freestream and protected warm2034 both pass zero-inner-miss, fixed-CFL, finite/sign and exact base/numbered endpoint checks. Flow linear iterations are71-72 fresh versus53 warm, below cap80. Warm native identity and all protected source hashes are unchanged. Ending lineages are3/2037; different starts are not a common-state convergence-speed comparison. Fresh force transients are large and neither branch qualifies the original three100-window screen. Five initialization audit/probe tests pass. No setting, physical claim or polar/optimization labels promoted. See fresh_warm3/REPORT.md.

Next: predeclare one continuous301-update freestream run at the same settings, with exact three-record pilot replay, late native/wall checkpoints, original three100-window acceptance, unchanged guard and a fixed operational timeout. Start from freestream again rather than append the short endpoint. This tests initial-state sensitivity; no convergence speedup, measurement agreement or automatic further extension is implied.

## Reference initialization audit - 2026-11-18

Read-only audit completed in output/e387_initialization_audit/20261118/reference_route. Four pinned tutorial/harness/mesh identities and four tagged source files verified. The reference starts from freestream, permits100,000 iterations and has a20-index startup regression; neither establishes convergence within301 updates. Current mesh, incidence, turbulence inputs and numerical settings differ. Tagged defaults establish viscosity ratio10, preconditioningNO and flow update limit0.2 in the reference. No required preliminary solve or broken restart chain was found. File-aware recursion verifies both selected endpoint lineages at2034 without counting input aliases as completed failed/cap20 attempts; all counted endpoints meet their inner targets. This is restarted ancestry, not one continuous2034-update history. Three focused arithmetic, synthetic lineage/tamper and archive tests pass. No root cause, convergence or physical release.

Next registered decision: a three-update freestream/warm initialization-feasibility pair at current CFL20 settings, with warm source2034, identical mesh/physics/numerics, zero-miss/finite/sign requirements, retained evidence, existing guard and300-second per-case bound. Any miss fails feasibility even though three records cannot trigger the five-miss guard. This is a startup diagnostic, not speedup or aerodynamic qualification. See reference_route/REPORT.md.

## Completed continuous CFL2/20 study - 2026-11-18

Completed output/e387_acoustic_cfl_long/20261118/matched301: both branches finish 301 uninterrupted updates from identical protected state 1733, ending at lineage 2034. The only paired configuration difference is CFL_NUMBER=2/20. Physics, scalar factor 1, cap 80, tolerance 1e-6 and original acceptance remain unchanged. Both ten-record pilot prefixes reproduce exactly; all six native/wall checkpoint pairs per branch pass limited finite/sign checks, with unchanged protected sources, earlier checkpoint identities and matching base/final numbered endpoints. Both have zero flow/SST/LM inner-target misses. Frozen histories and checkpoint checks are retained in verified_000050 through verified_000300. Five focused tests pass and both generated figures were inspected.

Both branches FAIL every force-stationarity criterion and the original density/transition residual screen. Final100 force spans (CL/CD/CMz) are 1.761/2.997/1.512% at CFL2 and 2.985/15.725/0.907% at CFL20, against 0.1%. Worst final100 density logRMS is -9.073218/-8.834124 and transition -2.120068/-2.168470, against -13/-6. Final100 wall Cf changes are 3.295/14.728%, Cp 1.530/7.022% and intermittency 2.929/11.267%. Flow linear ranges 35-37/46-53 remain below cap80. Concurrent timings do not establish serial speedup. Higher CFL produces larger evolution but does not establish convergence within the declared budget; no setting, coefficient, polar or optimization label is promoted. All workers have finished. See matched301/REPORT.md and analysis.json.

Next review the pinned official reference initialization/convergence strategy against this warm-start trajectory before registering a new recovery experiment. Preserve the completed negative result; do not blindly increase CFL or extend runs indefinitely. Any new test needs a concrete hypothesis, bounded budget, retained outputs and unchanged acceptance. Model changes would be separate diagnostics, not validation of the present LM solution. Actual-section polars, qualified DMS, unsteady wake/ripple and physical validation remain downstream; AC stays deferred.

## Latest controlled comparison - 2026-11-18

The recovered matched301 comparison completes in output/e387_warm_cfl_long/20261118/recovered301: both continuous one-thread branches start from identical protected state 1409 and complete 301 finite records with zero inner-target misses and verified finite/sign checkpoints at lineage1510/1610/1710. Final base/numbered identities match. All 80/64 interrupted records and both20-update pilot histories replay exactly. The original incomplete attempt remains preserved with unknown interruption cause; no solver/physical failure is inferred from that interruption.

Both branches FAIL every declared force stationarity criterion and the original density/transition history screen. Final-window force spans (CL/CD/CMz) are 2.534/3.496/3.217% at CFL2 versus 4.339/7.309/3.656% at CFL5, against0.1%. Worst final-window density logRMS is -9.06185/-9.03573 and transition -1.97845/-2.08455 versus targets -13/-6. Direct final100 wall Cf changes are 3.938/7.841%, Cp1.850/3.939%, intermittency3.485/6.988%. Flow inner ranges32-35/39-45 stay below cap80. Larger field changes do not demonstrate faster convergence; concurrent timings do not establish serial speedup. No setting, coefficient, polar or optimization label is promoted. Four focused configuration/archive tests pass and both figures were inspected. See recovered301/REPORT.md.

Read-only final100 regional analysis is complete in output/e387_late_state_regions/20261118/final100. Near-airfoil relative area-weighted velocity changes0.411/0.801%, gamma3.607/4.130%, transition-Re2.566/5.412%; downstream omega changes5.156/16.285%. The near-airfoil region has98.77% of nodes but0.02283% of assigned area, while downstream holds most of the area-weighted squared gamma/transition-Re change. These normalizations differ; state changes are not algebraic residuals, physical error or a cause. Four additional focused tests pass and the figure was inspected. No labels are released.

Endpoint residual export is complete in output/e387_endpoint_residuals/20261118/end1710: one isolated update per1710 endpoint preserves originals. All six raw density/transition RMS exports match same-probe history within6.85e-9 log units. Tagged source traces stored RHS/pre-solve RMS versus solution-update stages. Raw downstream shares are97-98% for intermittency and84-95% for transition-Re; area-normalized diagnostics instead emphasize near-airfoil nodes. These alternatives do not replace history/force gates or identify a cause. Three focused tests pass and the figure is inspected.

The bounded shared scalar1/4 probe is complete in output/e387_scalar4_probe/20261118/matched20. Both20-update branches from identical CFL2 state1710 meet all inner targets and finite/sign checks, with matching base/numbered endpoints at1730 and exact one-update control replay. Factor4 lowers final-ten mean transition-Re logRMS by0.23235 and intermittency by0.03417; maximum force differences are CL2.30e-8, CD1.90e-9, CMz9.11e-9. Wall Cf source-to-end changes remain0.771573% in both; paired intermittency changes1.9933%. Four additional tests pass and the plot is inspected. Ending spatial residuals were not re-exported for this20-update test. No factor, coefficient or label is promoted.

Flow update-limit/local-time diagnostic is complete in output/e387_flow_update_probe/20261118/matched3. Matched three-update MAX_UPDATE_FLOW0.2/1.0 cases from identical state1730 produce exactly equal histories and byte-identical native/wall endpoints at1733, with zero inner misses and unchanged sources. The default limit is not shown to control this trajectory; no under-relaxation factor is directly exported or inferred as universally1. Runtime wall flow dt median is4.974e-6; SST dt/flow dt is1 everywhere at scalar factor1. Exported extrema agree with history within4.0e-7 relative. Matched first-layer velocities evolve from7.34-7.50% of freestream at1409 to6.38-6.53% at1733, with zero wall speed and spacing1e-5. These are sparse saved-state observations, not thickness or physical-time measurements. Four focused tests pass and the plot is inspected.

Spectral reconstruction is complete in output/e387_spectral_reconstruction/20261118/verified1733. Source-derived median-dual geometry and spectral formulas reproduce every exported local dt within1e-5 relative (maximum9.828e-6; wall maximum4.067e-7). All175775 nodes select the reconstructed convective/acoustic branch; minimum dt_visc/dt_conv is1.1559 globally and1.2761 at the wall. Wall acoustic spectral share is at least99.9465%. Five analytic/provenance tests pass and the plot is inspected. This identifies the active formula in the saved state, not a root cause, unselected internal-array measurement or physical error.

The bounded acoustic-CFL test is complete in output/e387_acoustic_cfl_probe/20261118/matched10. Both10-update branches from common state1733 pass the registered numerical feasibility checks with zero inner misses, finite/sign endpoints at1743, matching base/numbered identities and unchanged sources. CFL20 requires47-48 flow linear iterations versus35 at CFL2, below cap80. Initial Min/Max dt ratios are exactly10. Candidate force evolution is larger but density/transition residual levels are higher during this transient; smaller CD is not a performance gain or convergence proof. Four additional focused tests pass and the plot is inspected. No production setting, coefficient or label is promoted.

Next predeclare a continuous guarded convergence study with late native/wall snapshots and unchanged three100-window force/density/transition acceptance. Compare settings from a common native start when claiming comparative performance, retain any later cap binding, and do not join restarted histories as one uninterrupted run. The acoustic branch is identified and CFL20 has short-run headroom; a root cause, convergence speedup and physical accuracy remain unproved. Actual-section/DMS/wake/physical-validation gates stay downstream.

## Prior bounded probe - 2026-11-17

The source-based matched warm CFL 2/5 probe in output/e387_warm_cfl_probe/20261117/matched20 completes 20 updates each from identical state 1409. Both have zero inner misses and finite/sign endpoints at lineage 1429, with exact base/numbered identities and unchanged source hashes. CFL 2 uses 32 flow linear iterations/update and 111.27 seconds; CFL 5 uses 39-40 and 139.28 seconds. Cf changes from source are 0.9403% versus 2.3072%; final-ten density/transition-Re residual means are higher for CFL 5. Larger evolution is not proof of faster convergence. No setting, coefficient or polar is promoted. The original three-window gate has insufficient history for either branch.

Next, if pursuing pseudo-time acceleration, predeclare a longer matched-start comparison with retained late native/wall windows and unchanged guards/targets. Do not select CFL 5 merely because CD decreases faster, confuse pseudo-time with physical time, or run another unbounded extension. Actual-section/DMS/wake and physical-validation gates remain downstream. See matched20/REPORT.md. The source audit is in output/e387_flow_step_audit/20261117; the near-wall audit below remains valid.

## Current audit - 2026-11-17

Read-only near-wall/reference audit at saved factor-1 state 1409 is complete in output/e387_nearwall_audit/20261117/state1409. Native and exported wall velocities are zero. Nondimensional values recover Re = 200000; Sutherland viscosity agrees within 5.44e-7 relative. Independent pressure reintegration agrees with printed six-decimal coefficients within 4.45e-7 absolute. Ten topology-selected first-layer samples show 7.33-7.50% freestream tangential velocity at about 1e-5 normal spacing; their one-sided shear estimates closely match exported tangential Cf. Full viscous traction and exported tangential Cf differ by definition in pinned SU2 source. This supports internal consistency of the saved steep gradients, not convergence or a physical cause. Source artifacts remain unchanged; no new CFD is run and no coefficients are released.

Next trace the flow pseudo-time and implicit diagonal in tagged source before declaring a bounded warm-start flow-CFL sensitivity from state 1409. Higher flow CFL also changes coupled scalar time steps at fixed scalar ratio. Preserve physics, linear tolerance, guards and qualification gates. Do not infer a remedy from this audit or extend low-CFL runs indefinitely. The earlier scalar comparison follows as history.

## Current numerical result - 2026-11-16

The shared SST/LM factor-1/factor-2 comparison is complete in output/e387_scalar_step_comparison/20261116/recovered100: both branches have 100 matched updates from state 1309 and finite/sign endpoints with all inner targets satisfied. The original control timeout at 88 records is preserved; its replacement reproduces all 88 records exactly with identical case/input bytes. The completed candidate is reused unchanged by hashes. Only operational budget changes during recovery; no CFD setting or qualification gate changes.

Factor 2 lowers several scalar residual measures (transition-Re final-ten mean log RMS difference -0.23810) but maximum force-trace differences are only CL 3.20e-8, CD 1.13e-8, CMz 1.712e-8. Both cases still change source-to-end wall Cf by 4.824%. Friction supplies about 91% of current reported drag (unconverged). Five focused provenance/data tests pass and the comparison figure is inspected. No scalar setting, coefficient, polar or design label is promoted; 100-sample branches cannot qualify the original three-window gate.

Next audit near-wall velocity/no-slip/shear, viscosity/reference scaling, and flow pseudo-time/linear conditioning at the saved factor-1 control endpoint (lineage 1409) before selecting one bounded warm-start flow-convergence test. No root cause is established. Keep geometry, physics and release criteria fixed; actual-section/DMS/wake and physical-validation gates remain downstream. See recovered100/REPORT.md.

## Prior checkpointed continuation

The following result and its then-current next steps precede the completed scalar test above.


The continuous301-update numbered-checkpoint continuation in output/e387_checkpoint_continuation/20261116/block01 completes from1008 to1309 in27.10min. All301 flow/turbulence/transition inner targets pass (flow32-50 iterations). Retained native/wall pairs at completed branch updates101/201/301 are finite, pass limited signs and have verified counter/hash mapping. The automatic history guard does not trigger; no intermediate restarts occur.

The original history screen still FAILS all forces/residuals: final-window relative force spans CL5.523%, CD4.678%, CMz7.670%; worst density logRMS -9.03830 and transition-Re -1.84013. Direct FINAL100 wall changes are Cp3.243%, vector Cf5.219%, intermittency4.608%, y+2.647%. Wall evolution is observed directly, not inferred from startup. No physical/polar/optimization label is released.

Next investigate slow coupled settling using retained late states and pinned scalar time-step source before another long extension. Trace applicability to this preconditioned setup, then declare one bounded matched-start sensitivity test if supported. No new scalar step, cause, threshold or cap change is promoted. Mesh/domain/inflow/experimental and actual-section/DMS/wake gates remain downstream. See the current trial REPORT.md.

The matched checkpoint-policy check in output/e387_checkpoint_policy/20261116/matched3 passes: numbered output preserves three-update histories/native/wall data exactly. Source plus observed counters establish frequency100 snapshots at completed updates101/201/301. The completed continuation above uses this verified output-only procedure.

Automatic history guarding is verified in output/e387_checkpoint_policy/20261116/guarded3:37 backend tests pass and the guarded three-update replay exactly matches prior native/wall/history outputs. The completed continuation above enforces the five-consecutive-miss/nonfinite stop rule automatically and retains failure metadata.

Shared scalar-step source trace is recorded in output/e387_scalar_step_audit/20261116. Both SST and LM use the configured scalar factor; the shown inherited step scales their dt relative to flow dt. Current factor1 and fixed flow CFL2 are verified. A matched100-update factor1/2 trial from1309 is declared with no other setting/physics changes or relaxed gates. This is a numerical sensitivity hypothesis, not an identified cause or qualified point.

## Earlier numerical investigations

The entries below preserve the investigation history and its then-current next steps; the current decision above takes precedence.

Earlier result (2026-11-16): the301-update unchanged-CFL2 continuation in output/e387_acceleration_continuation/20261116/block01 completes but FAILS every force/residual history criterion. The endpoint is finite and all inner targets pass; substantial wall evolution remains. There are still no qualified actual-section polars or optimization labels. Next distinguish startup/initialization evolution from persistent nonlinear/low-Mach conditioning through a bounded matched-start investigation supported by solver/source evidence; no cause is established by this result. Preserve the original gates and avoid further inner-cap changes without new evidence. See that folder's REPORT.md for the current decision; the entries below preserve the investigation history.

Source audit now recorded in output/e387_lowmach_audit/20261116: tagged v8.6.0 defaults disable LOW_MACH_PREC; the inspected implicit path changes the pseudo-time diagonal when enabled. One100-update NO/YES matched-start comparison from checkpoint702 is declared, retaining CFL2 and all physical settings. This tests a conditioning hypothesis, not an established cause. No CFD or release follows from this audit alone.

Matched low-Mach trial completed in output/e387_lowmach_comparison/20261116/matched100: both100-update branches finite, paired only LOW_MACH_PREC. Control meets100/100 flow inner targets; ON misses100/100 at cap20, despite lower density RMS. Neither qualifies force/transition convergence. Next five-update ON cap80 probe from the same702 start will test target recovery without changing physics or tolerance. Do not declare a preconditioner cure or physical cause.

The follow-up five-update cap80 probe is retained in output/e387_lowmach_linear_probe/20261116/cap80. From the identical702-state input, preconditioning ON now meets every inner target using58-68 flow iterations. Large force excursions persist. This resolves short-interval budget sufficiency only; no setting/polar is promoted. Next longer preconditioned study must retain this tolerance, monitor target attainment, declare its computational budget and apply the full original history screen. See the probe REPORT.md for current interpretation and limits.

Four-thread five-update replay in output/e387_thread_repeat/20261116/threads4 fails predeclared field/force/inner-target tolerances (4/5 flow misses). Retain one thread for the longer cap80 continuation from serial707; faster sampled compute time does not override the gate. No physical inferiority or cause is inferred from this short execution test.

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

The first fresh measured-reference convergence block is retained under output/e387_measured_convergence/20261115/block01: 301 fixed-CFL=1 updates complete, but all force/residual convergence checks fail; late transition residual grows. All inner linear targets pass. Endpoint max y+=0.788 is unconverged and does not qualify wall resolution. A finite 175,775-point SST-LM checkpoint is preserved; an isolated one-update restart-load probe succeeds without altering it (main count301, separate probe count302). Next diagnose numerical stability with a controlled, registered continuation comparison; do not extend blindly or release coefficients. The original tutorial trajectory and CAD remain unchanged.

The matched-start fixed-CFL diagnostic is retained under output/e387_cfl_comparison/20261115/matched100: two100-update forks at CFL1/0.25 differ only in CFL_NUMBER. Both density and transition-Re residuals grow; every inner solve reaches target. At nominal sum(CFL)=25, force differences are <=0.0041%, supporting slower advancement rather than a demonstrated lower-CFL cure; this is not physical-time equivalence or experimental accuracy. No setting/polar is promoted. Next localize residuals on the new hybrid mesh and relate them to wall/transition/inflow and local geometry before another repair hypothesis. Do not reuse the old all-quad tutorial hotspot conclusion without new evidence.

New hybrid-mesh residual localization is retained under output/e387_hybrid_residuals/20261115/endpoint401. A separate one-update probe from the preserved CFL1 endpoint401 verifies raw export/history RMS within 4.5e-9 log units. Transition-Re squared-residual share is 50.22% upstream, 41.49% downstream and 0.00862% in the near-airfoil box; density is mostly upstream. Hotspot incident cells have regular positive corner metrics. These are unweighted algebraic shares, not volume-normalized physical error or near-wall acceptance. Sparse unconverged TKE/velocity ratios are recorded, not calibrated. Next examine control-volume scaling and regional state evolution under pinned solver definitions before another repair; keep the failed global/force screen and all physical eligibility gates intact.

Residual scaling is now audited under output/e387_residual_scaling/20261116/endpoint402. Pinned source plus median-dual reconstruction shows areas spanning >11 orders of magnitude. Raw RMS localization does not imply an outer-only problem: area-weighted (R/A)^2 share near the airfoil is 99.95% for density, 99.96% for intermittency and 16.50% for transition-Re. The prior raw shares remain correct but cannot qualify near-wall convergence. Original acceptance thresholds are unchanged; added norms have no adopted release thresholds. Next compare the saved native states at updates301/401 with regional point/area weights before any repair hypothesis; no new CFD was needed for this audit.

Saved-state evolution is now checked under output/e387_state_evolution/20261116/updates301_401 with no new CFD. Native coordinates/order, source/config hashes, lineage and audited nodal-area mapping agree. Over100 fixed-CFL1 updates, near-airfoil area-weighted velocity changes6.92%, intermittency5.67%, transition-Re8.29%; wall Cp changes61.24% and Cf14.83% in point-weighted relative L2. These are state changes, not experimental errors. Both near-wall and outer fields remain unsettled; remote raw RMS cannot qualify the wall solution. Next consider one bounded conservative acceleration/initialization study with matched control and unchanged gates, rather than accepting lower CFL or tuning to measurement.

A single conservative acceleration candidate is retained under output/e387_acceleration/20261116/cfl2. Fixed CFL2 completes100 updates from the same301-update source as the cached CFL1 control, differing only in CFL_NUMBER. All inner targets/sign checks pass and force progression is close at nominal sum(CFL)=100 (candidate50/control100), but histories are oscillatory and too short for qualification. No repair/polar is promoted. After checkpointing, use a separate301-update continuation at unchanged CFL2 to evaluate the existing three-window screen and wall evolution; preserve all source/control states.

1. Evidence/status repair: correct contradictions, produce machine-readable replay of the CFL observations, inspect the diff and checkpoint only the intended files.
2. Reproducibility: retain the same executable, physical inputs and mesh; document effective settings and transition restart fields. Run duplicate short continuations and a continuous-versus-split comparison with fixed CFL, one thread and matched total update count. Record raw histories, input/output hashes, alignment conventions, field/force differences and numerical tolerances. Restart differences must be characterized before interpreting parameter sensitivity. A failed reproducibility check blocks promotion, not investigation.
3. Numerical diagnosis: select one hypothesis based on that evidence. Record linear iterations/residuals for all relevant systems and CFL in history; compare matched starts, force trends, equation residuals and wall time. A bounded failed experiment may complete an investigation milestone but does not qualify coefficients.
4. Experimental validation: separately match a selected NASA E387 condition, contour/chord, inflow/transition assumptions and coefficient conventions. Quantify mesh/domain sensitivity and compare with measurement uncertainty. Do not calibrate numerical controls to force agreement.
5. Actual sections: demonstrate a credible route over representative shapes and required Reynolds/angle coverage. XFOIL successes at a few angles do not establish separated-flow accuracy. Preserve extrapolation/uncertainty provenance.
6. Rotor evaluators: qualify DMS applicability and demonstrate/qualify the 3D wake route. AC is deferred. Independent-strip mean invariance to spanwise phase cannot justify removing twist parameters.
7. Optimization: release sampling, sensitivity and Bayesian optimization only on eligible data; retain the agreed ten-design final CFD budget, with operating cases counted separately.

## Version control and scope

Commit/push each completed milestone, verify remote identity, and tag major verified baselines. Stage explicit paths only: unrelated tracked deletions and untracked artifacts exist. Do not restore, stage or delete them as part of this work. If environment permissions prevent a checkpoint, report that limitation and retain the prepared evidence. No new aerodynamic or physical validation is claimed by this status repair.
