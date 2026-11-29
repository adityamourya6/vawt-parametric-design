# Project checkpoints

## 2026-11-24 - Fluent proof test: optimisation shown in power and ripple
- #1004 (power pick) beats the baseline at TSR 1.25 and 1.5 (+0.068, +0.088 Cp); #62 (ripple pick) has 0.42x and 0.35x the baseline ripple; #1019 (balanced) improves power but not ripple (4-6x).
- Blades-only, relative to the baseline in the same unvalidated Fluent set-up. Report: `output/rotor_validation/20261123/fluent_three/REPORT.md`.

## 2026-11-23 - Bayesian optimisation on the QBlade screen; finalists reselected
- Pipeline check passed (snapped Matern 1.5 surrogate, LOO RMSE 0.0056; BO beats random on Hartmann-6 in 4 of 5 seeds). Two gate defects fixed and labelled (A6.2, A6.5/A6.5b).
- 20 BO designs, all valid; best screen mean Cp +0.0417 vs +0.0365 Sobol (gain 0.005, not resolved). BO predicted screen Cp with RMS 0.002.
- Finalists (section-3 rule on 75 valid designs): 10 BO designs, all 2-blade, Cp 0.035-0.042. Report: `output/screening/bo_v2/REPORT.md`.
- Contrast designs added at the user's request (A6.6): #62 (3-blade, lowest ripple), #54 (narrow chord), #51 (best 4-blade). Fluent list: 13 designs.

## 2026-11-23 - 64-design QBlade screen v2 complete
- 64 Sobol designs: 55 valid, 5 geometry-infeasible (outer radius), 4 not periodic (all 4-blade); 16 ripple-valid.
- Best mean Cp +0.036 (#39, 2 blades); 11 designs within the 0.04 unresolved band. Blade count (-0.67) and chord scale (+0.64) drive the screen Cp.
- 10 Fluent finalists picked by the section-3 rule (`output/screening/v2_64/FINALISTS.md`): 8 two-blade, 2 three-blade, all within 0.035 on screen Cp.
- Report: `output/screening/v2_64/REPORT.md`. QBlade ranks only, unvalidated; ripple unvalidated.

## 2026-11-23 - Fluent GPU campaign complete; QBlade calibration fails held-out test

- Fluent GPU: all 6 design runs (3 designs x TSR 1.25/1.5) and Cheng TSR 1.46 settled. Cheng Cp -0.117 vs measured +0.105; preregistered sign check finds no sign or geometry error, so Fluent does not reproduce Cheng (physics/numerics). Fluent and QBlade agree on design ranking (C08 > baseline > C02) at both TSRs; Cp RMS difference 0.05-0.07.
- QBlade constant calibration (preregistered, 60 cases, 4.1 h): best fit (2-point correction off, TF_OYE 6) fails all four held-out gates. Unchanged baseline is within 0.02 of Cheng at TSR 1.14-1.46 (post-hoc observation). Baseline settings kept.
- Videos now cover one full revolution; earlier runs re-rendered. Validation scope: no validated CFD; one measured rotor.
## 2026-11-12 - Matched CFL-adaptation sensitivity completed

- Ran two 301-iteration, single-thread forks from the exact 5,004-update checkpoint, differing only in CFL_ADAPT. Mesh, binary and initial force identities verified.
- Fixed CFL=1 passes force stationarity and lowers mean reported Re-theta residual by about 0.578 log10 orders, but both forks fail residual/overall screens. No accepted repair or polar coefficients released.
- Archived both fork states, controlled inputs, histories, source identities and inspected common-axis plot. All 144 tests pass; main trajectory and CAD unchanged.

## 2026-11-12 - Longer E387 block reaches 5,004 updates

- Completed an unchanged-settings 2,001-update continuation; only the run cap changed. Lift stationarity passes narrowly, drag change improves to 0.7689%, but moment/residual screens fail.
- LM_2 final-window mean worsens by 0.291 log10 orders, motivating a matched CFL-adaptation diagnostic. Added a guarded single-factor fork launcher; no main setting or repair accepted.
- All 144 tests pass. Retained 5,004-row history, native checkpoints, identities and inspected plot. No qualified polar or CAD performance released.

## 2026-11-12 - Original NASA E387 measured-reference inputs prepared

- Preserved NASA TM4062 and manually checked three nearby Re200k/Mach0.06 measured rows against the original scanned Table B1 page. OCR/theoretical Table B2 values are not substituted.
- Recorded hashes, public-use rights and explicit angle/geometry/inflow/sign matching prerequisites. No interpolation, fitting or physical validation claimed; active solver inputs unchanged.

## 2026-11-12 - Strict live monitoring for long SU2 runs

- Added a live CSV reader that omits only an unfinished trailing record while preserving strict errors for complete malformed/nonfinite data. Reports rolling force flags and global iteration offset without claiming completed-run validation.
- All 143 tests pass. The longer E387 block remains active; physical eligibility is unchanged.

## 2026-11-12 - Longer continuation-cap comparison guard

- Continuation reports now distinguish a positive integer iteration-cap change from physics/numerics changes; unexpected solver or CFL changes remain rejected.
- Added cap validation and guard tests. All 141 tests pass. The 2,001-iteration continuation is running with no model/mesh/numerical changes; no acceptance claimed yet.

## 2026-11-11 - E387 third block and normalized boundary mass diagnostic

- Completed 3,003 main iterations with identical case settings/mesh/one thread. Lift/drag mean-window changes improve to 0.1385%/2.3546%; overall convergence still fails.
- Mean density and transition residuals improve, but intermittent density spikes remain in the worst-window screen. No samples or thresholds changed to promote acceptance.
- Added a closed-boundary momentum-flux audit and independent final-checkpoint probe. Normalized far-field imbalance is 5.1084e-8 at exported precision; physical/force gates remain false.
- All 139 tests pass; archived new checkpoint, lineage, histories and inspected plot. CAD and approved rotation unchanged.

## 2026-11-11 - E387 second steady block: continued progress, no convergence pass

- Continued 1,001 iterations from the prior checkpoint: 2,002 total updates. Mesh/physics/settings/one thread preserved; only restart controls differ.
- Lift mean-window change improves 3.353% to 0.4837%, drag 12.421% to 4.7952%; moment stationarity passes. Density/transition residual and lift/drag gates still fail.
- Preserved immutable restart input, new checkpoint, raw/local and stitched/global histories, input/source hashes and inspected joined plot. No qualified polar or CAD metrics released.
- All 137 tests pass, including checkpoint identity, first-force continuity, unchanged physics and global-index integrity. CAD and approved rotation unchanged.

## 2026-11-11 - Immutable steady restart and offset history support

- Added separate restart_input.dat and restart_flow.dat paths so continued runs cannot overwrite their source checkpoint. Recorded input identity and explicit global iteration offset.
- Added consecutive-history stitching without changing raw local histories; steady restart does not claim bitwise continuity of pseudo-time/CFL state.
- All 135 tests pass, including restart input/output separation and offset rejection. Extended continuation is running; no convergence or aerodynamic acceptance claimed by this code step.

## 2026-11-11 - Extended E387 convergence experiment and wall/mass probes

- Completed 1,001 one-thread SST-LM iterations on unchanged benchmark mesh/physics. All force-stationarity and transition/density residual screens fail; no converged polar coefficient released.
- Added three-window convergence assessment and inspected full-history visual. Final checkpoint wall-output probe reports max y+ 0.3514; signed mass-flow output established, normalized balance acceptance pending.
- Retained final and shared first-checkpoint continuation inputs, corrected output-route evidence and source hashes. Finer-mesh/physical comparison remains gated by baseline convergence.
- All 132 tests pass; CAD, approved rotation and actual-design eligibility unchanged.

## 2026-11-11 - E387 low-Re transition backend startup qualification

- Selected supplied E387 Re200k/Mach0.06/2-degree benchmark and ran SST-LM and SA-LM for 21 startup iterations at one thread. Both export finite force and transition residual histories.
- Documented tutorial reference execution as two MPI ranks; no exact match or converged/physical polar validation claimed for single-thread OMP startup.
- Batch output configuration now replaces existing history options and records thread count. All 128 tests pass; source/mesh provenance and null qualified metrics retained.

## 2026-11-11 - SU2 serial regression discrepancy resolved

- Controlled one/two-thread comparison at exact official iteration index isolates thread count as the observed cause. One thread matches all four published values within 4.34e-7; two threads reproduce prior mismatch.
- Qualification runs now default to one thread. Preserved both runs and numerical comparison; physical/low-Re transition gates remain false.
- All 126 tests pass; CAD and operating policy unchanged.

## 2026-11-11 - Preserve solver evidence bytes in Git

- Disabled text newline conversion for the SU2 evidence archive so recorded binary-byte input hashes survive checkout. Native mesh trailing whitespace is preserved as solver output.
- Verified every indexed solver input against its recorded SHA-256; no numerical inputs or working-file content changed.

## 2026-11-11 - Working SU2 backend and section mesh import

- Installed official SU2 8.6.0 Windows OpenMP outside the project; verified version, batch launch and supplied incompressible NACA0012 force export. No usable Fluent executable found in inspected tree.
- Converted actual-section mesh to SU2 and completed five viscous smoke iterations with force histories. Preserved initial config failure and corrected moment reference; no converged custom coefficients claimed.
- Exact supplied serial-regression values differ from the two-thread Windows run at iteration 20. Recorded discrepancy explicitly; numerical/physical benchmark gates remain false.
- Added batch adapter, release/input identities and failure/finite-history checks. All 124 tests pass; no solver binaries, restart files or CAD changes committed.

## 2026-11-11 - Approved rounded-edge-first rotation and section-CFD pilot

- Recorded user-approved opposite-CAD rotation (motion sign -1, angular axis +Y) without changing geometry or geometric sign conventions. Recomputed baseline coverage; wind/TSR inputs remain provisional.
- Prepared unchanged midspan section, seven Re100k angle cases, force projections and mesh/time/domain verification plan. No solver-specific flow case or coefficients claimed.
- Generated Gmsh 4.15.2 mesh: 31,384 nodes, 46,678 surface elements, positive scaled Jacobians and independent area checks. Wall/mesh/flow qualification remains pending.
- Local solver discovery found no usable CFD backend in inspected routes. All 122 tests pass; CAD and aerodynamic eligibility unchanged.

## 2026-11-11 - Actual baseline orientation and broad-angle XFOIL feasibility

- Audited all 17 baseline strip orientations and both signed-motion coverage campaigns. Rounded-edge-first opposite CAD phase remains a diagnostic recommendation, not approved rotation.
- Ran unchanged midspan section at Re100k and eight angles with 160/240 panels: 2/8 and 4/8 saved convergences; both fail at 20 through 50 degrees.
- Retained failed points, source/solver identities and raw evidence. Panel differences prevent qualification; no broad-angle polar or actual-CAD power released.
- Added an inspected section/convergence visual and report. All 120 tests pass. CAD, geometric signs and physical eligibility unchanged.

## 2026-11-11 - Horizontal-strip CAD DMS adapter controlled verification

- Added station-frame/shape-aware strip evaluation with shared angular speed, local quarter-chord radii and horizontal dY integration. Strict induction and null-on-failure behavior retained.
- Straight and nonlinear spanwise phase fixtures reproduce strict straight Cp and cell inductions to numerical precision. Variable radius/chord test matches independently solved strip sums.
- Archived controlled geometry/results and source hashes. All 118 tests pass, including polar-failure and invalid-radius checks.
- Actual-CAD eligibility remains false pending section polars, rotation and physical applicability; this is software consistency, not aerodynamic validation. CAD and existing solver defaults unchanged.

## 2026-11-11 - Versioned evaluator interface and CAD input preflight

- Added an explicit supported reference API returning Cp/Cq, power, torque, numerical status and constrained cells. Unsupported geometry, fluid, polar and rotation inputs are rejected.
- Added SI geometry/frame/integration checks, section-polar identity/qualification checks and sampled polar-coverage diagnostics for explicitly chosen rotation.
- Preflighted all ten accepted CAD exports. Geometry checks pass; actual-CAD metrics remain null pending rotation, qualified section polars and CAD-adapter qualification.
- Archived reference example, per-design blockers and input/source hashes. All 115 tests pass; CAD, strict solver defaults and aerodynamic eligibility unchanged.

## 2026-11-11 - Azimuthal refinement of constrained compatibility fixture

- Completed 15 runs across TSR 2/2.5/3 and 72/144/288/576/1152 azimuthal cells. All pass the declared two-finest-step 0.5% numerical screen.
- Final refinement changes are 0.002651%, 0.000446%, and 0.000702%; constrained states remain about 12-13% and are explicitly retained. No physical validation promoted.
- Archived cell-level states, source identities, numerical report and inspected plot. Strict solver defaults, reference inputs and accepted CAD unchanged.
- All 111 tests pass, including wake pairing, mean-wake normalization, torque integration and gate separation.

## 2026-11-11 - QBlade compatibility extended to TSR 2.5 and 3

- Parameterized the straight-fixture compatibility replay and archived all three TSRs without fitting. Cp differences are -0.00373%, -0.29324%, and -0.21574%.
- Preserved six native downstream iteration-limit flags each at TSR 2.5 and 3. Outside those cells, disk-speed errors remain below 0.00035 m/s.
- Recorded permutation-based curve identity evidence, per-cell results and source/input hashes. Native higher-TSR Cp remains unqualified; no aerodynamic gate promoted.
- All 109 tests pass. Strict solver defaults, native references and accepted CAD unchanged.

## 2026-11-11 - Downstream QBlade convention and complete TSR 2 compatibility replay

- Identified distinct paired-wake kinematics and mean-upstream-wake loading normalization; 29 interior downstream native cells agree within Ct residual 7.86e-5.
- Implemented an explicit diagnostic compatibility replay with conditional nonpositive disk-speed floor and inferred induction limits. Independent 72-cell Cp differs from QBlade by 0.00373%; nine constrained cells remain labelled.
- Independent integration of native force histories reproduces Cp within 1.51e-8. Archived full cell evidence and a report; strict solver defaults and CAD unchanged.
- All 107 tests pass. Agreement is limited to the straight TSR 2 fixture; no aerodynamic or actual-design acceptance.

## 2026-11-11 - Isolated QBlade TSR 2 cell match

- Archived isolated native histories; reproduced kinematics and linear-Re polar lookup within export precision.
- Added explicit arc-width and classical/Buhl reference options; original defaults unchanged.
- Matched 34 interior upstream loading states closely. Full replay remains incomplete at near-zero downstream inlet; no clipping or partial power released.
- All 105 tests pass. Downstream wake and boundary iteration conventions remain unresolved; no aerodynamic acceptance or CAD changes.

## 2026-11-11 - Native QBlade matched-input reference route established

- Launched the user-supplied QBlade CE 2.0.9.7b, exported the supplied Sandia sample's full-angle multi-Re tables and created a separate straight-blade comparison project without overwriting the supplied project or changing accepted CAD.
- Ran TSR 2/2.5/3 externally and archived native project, Cp, azimuthal induction/velocity and iteration histories. Two exported curves reach the 500-iteration limit; reported Cp values are not promoted as validated targets.
- Added strict ASCII readers and twelve same-input Python replays. Two continuous-option TSR=2 cases converge numerically; the others remain null. Momentum/interpolation and convergence-method equivalence is still pending.
- Verified that the native plotted induction uses global free-stream normalization, requiring conversion before comparison with local downstream induction. Added a visual report, tool/input hashes and license provenance. All 102 tests pass; no aerodynamic or rotor-refinement acceptance claimed.


## 2026-11-11 - Full-rotor cell integration and search-domain controls

- Added optional Gaussian force/shaft-moment integration at actual cell-node positions with exact projected cell width. Midpoint behavior remains the default and reproduces the prior coarse result.
- Ran 36 matched quadrature cases and 12 induction-domain extensions. Finer rotor grids remain incomplete; some wider-domain trials expose source-polar coverage gaps. No failed result is promoted to a power prediction.
- Added residual-range diagnostics and independent adaptive torque/momentum checks. A loaded-cell torque integral agrees within 0.035%; all 97 tests pass.
- Recorded source/numerical fingerprints and explicit limitations. Accepted CAD, source polars, default closure and default search limit remain unchanged; no external aerodynamic validation claimed.


## 2026-11-11 - Explicit continuous-closure development experiment

- Added an optional published continuous Steiros-Hultmark equation 4/6 relation while retaining the original piecewise closure as default. High-induction use explicitly flags the omitted empirical correction.
- Matched frozen-cell experiments resolve all three branch-gap cells with residuals below 5e-16. Matched full-rotor runs still fail admissible-root checks, so all continuous-option power metrics remain null.
- Archived both six-case campaigns, numerical/source identities and comparison results. Inputs, root-scan nodes and tolerances match; no CAD, source polar or accepted geometry changed.
- All 94 tests pass, including continuity, optional-model identity and failed-result gates. No DMS refinement or aerodynamic validation is claimed.


## 2026-11-11 - DMS failed-cell diagnosis and failure provenance

- Independently replayed five archived failed cells at 1,003 induction points each. Scalar and vector loading agree within 8.89e-15; three failures encounter a literal momentum-closure branch gap and two retain positive residual through the sampled search domain.
- Added frozen-inlet finite-cell integration, search-extension and zero-drag causal controls. These diagnostics change no production model, omit no actual drag, and release no repaired power result.
- Reviewed a pinned legacy QBlade source fork without claiming a current or matched numerical benchmark. Added residual plots and source/result fingerprints.
- Fixed failed solver returns to preserve numerical controls and closure identity. All 91 tests pass; CAD and archived input results remain unchanged and the DMS refinement gate remains unpassed.


## 2026-11-10 - Shared metrics and guarded DMS development path

- Implemented signed mean power/Cp/Cq, periodic averaging and a versioned corrected actuator closure, with independent force/sign and manufactured-root checks.
- Imported an independent NACA0021 development fixture with provider DOI, source/archive hashes and full license notice; it is never substituted for recovered CAD profiles.
- Added paired upstream/downstream straight-blade DMS development runs. A coarse case converges but finer grids fail the admissible-root gate, so no production performance, matched benchmark or aerodynamic acceptance is claimed.
- Preserved preflight evidence separately from checked results and documented the azimuth mapping correction. All 88 tests pass; accepted CAD and original polar data remain unchanged.


## 2026-11-09 - Polar coverage and signed-motion diagnosis

- Derived provisional zero-induction Re/angle coverage for all ten accepted geometries, and archived an opposite-motion diagnostic without changing CAD or production sign conventions.
- Completed 38 actual-section XFOIL requests: a controlled 2x2 numerical matrix plus representative sections and transition sensitivity. No numerical setting completes the five-angle baseline test; changed transition assumptions improve small-angle convergence but are not validated substitutes.
- Identified reverse-flow exposure under positive CAD phase with the current LE/TE convention. Opposite motion still requires broad-angle data. Actual-design DMS/AC rankings remain gated; benchmark implementation can proceed separately.
- Added reproducible probes, visual report, analytical coverage tests and raw-evidence hash checks. All 80 tests pass; no aerodynamic or CFD acceptance claimed.


## 2026-11-09 - Aerodynamic section and polar foundation

- Exported 170 SI horizontal-strip sections for ten accepted designs. Integrated blade volumes agree with native results within 0.0274%; CAD geometry remains unchanged.
- Added shared force/sign conventions, strict polar provenance, immutable cache and bounded interpolation with missing-point and unvalidated-production guards.
- Official external XFOIL smoke control passes; actual low-Re profile convergence remains incomplete. Archived commands, logs and null failed points. No DMS/AC performance or aerodynamic validation claimed.
- All 74 tests pass. Scope and next gate: `output/aero_foundation/20261109/REPORT.md`.


## 2026-11-09 - Native loft causal controls isolate thinning/twist interaction

- Completed 67 additional serial native trials: alternate selection locations, guide influence, closed/open surface lofts and twelve one-parameter controls. Positive controls pass; original native inputs remain unchanged.
- All four original thinned cases build when only total twist is reduced to 90 degrees. All four also build at thickness multipliers 0.9999 and 1.0001 with original twist. This isolates a conditional geometry interaction, without establishing a universal threshold or an internal kernel defect.
- C03 creates a valid no-guide solid at alternate selection locations; guided variants still fail. Surface-only and individual open-segment failures narrow the issue to surface construction rather than only end caps or sewing closed sides.
- Archived diagnostic native parts, checks and input definitions. No repair promoted, bounds changed, or finished-body/rotor/CFD acceptance claimed. The follow-up report distinguishes demonstrated causes from unobserved internal mechanisms.

## 2026-11-07 - Bounds-study failure diagnosis complete

- Classified C03â€“C06 as current native-loft construction limitations within approved input bounds; C07 remains a correct fixed-envelope rejection. Preserved frozen inputs and original results.
- Archived serial positive controls, 15 valid profile extrusions, paired-span trials, constructive feasibility analysis and eight one-parameter controls. Unit thickness permits native creation in all four failed cases; zero twist distribution permits two. These altered controls are not recovered original designs.
- Two joined-span diagnostic solids are valid and within the radius limit but fail stricter finished-boundary fidelity checks. Independent surface projections also expose the distinction between historical input-curve gates and finished-loft accuracy; no automatic fallback is promoted.
- Added diagnostic cubic profile probes, blocked their production acceptance, and passed the explicit native application handle to guide sampling. Added evidence/approximation regression checks. Native reference and geometric baseline remain preserved; no CFD or physical acceptance is implied.

## 2026-11-05 - Ten-design bounds study and fresh default pipeline evaluation complete

- Evaluated all ten frozen sampled designs plus the original default parameters. Six complete geometric passes: default, C01, C02, C08, C09 and C10. C03-C06 fail native guided-loft creation; C07 creates a valid blade but exceeds the unchanged radius limit. All rejected partial/native models and evidence are retained.
- The six supported deliverables contain 66 valid native solids in total, with 345 tested body pairs free of positive-volume overlap. All 80 intended interfaces pass native contact/temporary-union gates and 8,080 sampled contact points pass the joint-coverage criteria.
- Default blade reproduction remains within approximately 1e-9 mm of the preserved reference. Default supported conservative radial clearance is 0.010084578 mm; accepted sampled designs range from 0.176003223 to 9.080846283 mm.
- Published native part/IGES links, JSON/CSV outcomes, parameter-coverage/gate figure, per-stage logs, fingerprints and documented scope. Forty-four tests pass, including replay of archived coverage meshes and contact gates, original-vs-bulk sampling parity, baseline reproduction and retained rejections.
- Reopened all six saved supported deliverables after restoring the CAD automation setting, checked native body counts/faults and unchanged saved hashes, preserved source CAD, and left the freshly regenerated default model open. This completes a finite geometric evaluation, not full-domain, CFD, structural or physical validation.

## 2026-11-05 - Default baseline completes the parametric supported-rotor pipeline

- Fresh default blade reproduces the preserved original blade within approximately 1e-9 mm across 21,594 reference surface samples, with trim/closed-mesh checks also passing.
- Its replicated and regenerated supported rotor passes native rebuild, ten zero-fault solids, all 45 nonoverlap pairs, twelve contact/union checks and sampled joint coverage. Conservative radius upper 137.957406893 mm leaves 0.010084578 mm clearance to the unchanged default limit.
- Saved the complete native blade, rotor and supported-rotor artifacts with stage logs and fingerprints. This baseline verifies default-parameter pipeline generation; regenerated support joints are not claimed to reproduce the original penetrating joints.
- The remaining accepted sampled cases continue downstream. A temporary documented CAD automation batch mode reduces update overhead with a worker-exit restoration guard; validation criteria remain unchanged.

## 2026-11-05 - All eleven native blade attempts evaluated

- Finished fresh native generation attempts for the default baseline plus all ten frozen bounds-spanning designs: seven native blade solids, six blade/radius acceptances, four native guided-loft failures and one outside-envelope rejection.
- C09 and C10 pass native/radial gates, including the sampled twist-distribution endpoints +0.4 and -0.4 under their respective coupled inputs. This does not establish an independent feasible distribution interval.
- Archived all successful blade parts/IGES, rejected partial native parts, profile/thickness/guide checks and typed candidate decisions. Rotor, support and coverage stages now proceed only for the six accepted source blades.

## 2026-11-05 - Bounds sweep retains construction and envelope rejections

- C04, C05 and C06 join C03 as native guided-loft failures after successful input-profile and guide checks; each rejected partial native part is saved with its failure record.
- C07 builds a valid native blade but is outside the unchanged fixed envelope: sampled radius 145.800384407 mm, conservative upper 145.803487340 mm, limit 137.967491472 mm. Its typed candidate gate rejects downstream generation.
- C08 passes native blade and radial gates. Preserved these additional native outputs and stage evidence while the remaining frozen cases continue.
- Added a typed aggregate evaluation report/CSV/JSON and a parameter-coverage versus gate-outcome figure generator. Forty-one tests pass; this remains an in-progress geometric study, without CFD or physical evaluation.

## 2026-11-05 - Fresh baseline and initial sweep blade checkpoints

- The default blade regenerated through the native parametric path passes its native/radial gates and strict original-reference comparison: 21,594 surface samples, maximum difference approximately 1e-9 mm. Four exact knot-refinement rounds bound its radius at 137.957405893 mm under the unchanged fixed limit.
- Fresh C01 (known combined control) and C02 pass native/radial gates; C03 passes input-profile/guide checks but fails native guided loft creation. Preserved its rejected native diagnostic part and failure record.
- Added reproducible serial stage orchestration, diagnostic preservation, per-stage logs/cleanup and typed study summaries. Added explicit initial radial refinement selection without changing geometry, limits or acceptance guards.
- Accelerated dense guide evaluation through a read-only in-process macro using the same 1001 native parameters and acceptance criteria. Same-live-guide control agrees with external-COM samples within 7e-13 mm.
- Forty-one automated tests pass, including endpoint/count sampling checks and exact-circle refinement resolution. Remaining frozen cases and downstream rotor/support/coverage evaluation are in progress; no full-sweep or CFD acceptance is claimed at this checkpoint.

## 2026-11-05 - Frozen ten-design bounds sweep and default control

- Defined ten reproducible endpoint-inclusive, maximin-ranked coupled samples across all five continuous bounds, with blade counts 2/3/4 balanced 3/4/3. Included the known accepted combined candidate as C01.
- Added the unchanged default parameter set as a separate fresh-pipeline baseline, for eleven requested cases total. Validated input schemas, endpoint/rank coverage and count balance.
- Committed the sampling script, frozen inputs, manifest and evaluation plan before native generation. Evaluation retains rejected cases and will distinguish blade reproduction from regenerated support geometry; CFD and physical performance are outside this study.

## 2026-11-04 - Mathematical model and generation documentation

- Added MATHEMATICAL_MODEL.md covering all six independent controls, fixed/reference inputs, coordinate units, nonlinear twist and pitch, recovered spline/arc equations, chord-normal deformation, section placement, native loft and replicated rotor construction.
- Documented dependent support headings, elliptical blanks and native trim selection, conservative radius constraints, sampled joint coverage, numerical tolerances, workflow commands and the current worked candidate.
- Distinguished analytic intent from native representation and finite validation, preserved the guide-switch precision limitation, and explained static downstream CAD dependencies and copied central geometry. Linked the document from README.md and PARAMETERS.md.
- Cross-checked equations and example values against implementation and recorded inputs, checked local links and Markdown delimiters, and passed all 37 existing helical tests. Documentation only; no CAD geometry or CFD work changed.

## 2026-11-04 - Sampled joint coverage across all supported blade counts

- Added read-only native mesh/contact extraction and a coverage assessment for the existing two-, three- and four-blade supported candidates. Saved native CAD is unchanged.
- All 36 intended arm-end interfaces pass two-level projected-area checks against the 188.495559215 mm2 ellipse footprint, with estimated fine-mesh coverage 99.9957-99.9973 percent and maximum refinement change 0.016569 percent.
- All 3,636 native trimmed-face contact samples pass the 1e-4 mm gap criterion; maximum recorded residual is below 8e-15 mm. These are numerical residuals, not physical manufacturing tolerances.
- Preserved compressed meshes, sample CSVs, source fingerprints and per-interface criteria/results. Added rejection tests for partial projected coverage, gaps, insufficient samples, nonfinite data and unstable refinement; all 37 helical tests pass.
- Saved native fingerprints remain unchanged. Closed four idle CAD documents without saving and left only the supported three-blade candidate open.
- Coverage is a sampled native geometry assessment, not exact continuous coverage, structural bonding or CFD validation. Mesh preparation and operating conditions remain separate subsequent steps.

## 2026-11-04 - Supported two- and four-blade native variants

- Generated four/eight independently trimmed arms around the accepted two/four-blade nonlinear candidates. Saved native parts, IGES and fingerprinted validation reports.
- Native rebuilds pass with seven/thirteen zero-fault solids. All 21/78 body pairs have no positive-volume intersection; all 8/16 intended contacts have gaps below 2.3e-11 mm and form single zero-fault temporary union solids.
- Both variants retain the same conservative radial enclosure and 0.807054618 mm clearance to the fixed default limit.
- Extended the recorded support gates to all three approved blade counts; 33 automated tests pass. Added exact source-document path checking for native filename collisions.
- Joint coverage assessment follows as a separate step; structural and CFD validation remain pending.

## 2026-11-04 - Dependent native supports for the nonlinear three-blade candidate

- Recovered native Sketch18 ellipse placement and its 3.349509482 mm tangential offset from a separate rolled-forward inspection copy; preserved original CAD fingerprints.
- Derived both support headings from their own nonlinear twist stations: 87.596663521 degrees separation replaces the baseline fixed 90-degree copy.
- Generated six elliptical arms trimmed independently against the actual target blade and preserved central shaft/hubs. Kept hub-connected pieces, excluding bore and outboard remnants.
- The saved supported model rebuilds as ten zero-fault solids; all 45 pairs have no positive-volume intersection. All twelve intended contacts have gaps below 2.2e-11 mm and each forms one zero-fault temporary union solid.
- Native extreme-point enclosures keep supports inside the accepted blade envelope; conservative radial clearance remains 0.807054618 mm. Thirty-three automated tests pass. Closed six idle CAD documents without saving; only the supported three-blade candidate remains open.
- This is a changed-support experiment for one three-blade candidate, not full original-support reproduction or structural/CFD validation. Supported two/four-blade trials and interface coverage remain pending.

## 2026-11-04 - Native blade-count control

- Enabled approved integer blade counts 2/3/4 and added a separate blades-only rotor builder from fingerprint-verified accepted source blades. Rejects mismatched shape inputs.
- Created native multibody parts and IGES exports with equally spaced rigid copies about global Y. Native rebuilds, zero-fault checks and 100 corresponding surface samples per blade pass.
- All ten body pairs across the three trials have no native Boolean intersection; minimum distances are 210.852, 126.351 and 75.940 mm respectively.
- Inherited the source conservative radial enclosure under verified rotation with an additional 1e-6 mm guard, leaving 0.807055 mm clearance to the fixed default limit.
- Thirty automated tests pass. Audited saved model fingerprints, body counts and closest-point distances; closed five idle documents, leaving only the 3-blade rotor open. Preserved source CAD and baseline geometry. Supports, joints, CFD, physical validation and full-domain feasibility remain pending.

## 2026-11-04 - Quadratic nonlinear twist implemented and locally verified

- Implemented theta = theta_top + Phi*(1-s-a*s*(1-s)) consistently for guide points, section frames and connector targets. Derived local pitch replaces a misleading constant pitch for a!=0.
- Kept the original native helix for a=0. The native equation-curve attempt exceeded the unchanged guide tolerance; adopted a dependent 101-node end-dense 3D spline, validated at 1001 native parameters and all three profile anchors.
- Signed a=+/-0.1 and a combined five-control candidate pass native/profile/connector/guide/radial gates. Preserved the a=-0.4 loft failure and a=+0.4 outside-envelope rejection; full ranges remain uncertified.
- The ordinary a=0 baseline still matches 21,594 preserved CAD surface samples within approximately 1e-9 mm. The forced spline identity has approximately 0.006 mm sampled loft differences and fails strict reproduction/projection criteria; a reference-curve wrapper did not remove this documented precision limitation.
- Added guide evidence to candidate acceptance, retained diagnostic attempts and measured samples, and passed 28 automated tests plus compilation/whitespace checks. Visually inspected the combined model; closed 12 idle CAD documents, preserving source CAD and leaving only that model open.
- Saved plan, trial definitions, native outputs and validation reports on the experimental branch. Rotor replication, supports, CFD and physical validation remain outstanding.

## 2026-11-04 - Nonlinear twist implementation plan

- Recorded the quadratic distribution family with the verified blade handedness: theta = theta_top + Phi*(1-s-a*s*(1-s)).
- Planned consistent section/guide/connector placement, preservation of the a=0 helix path, native guide accuracy checks and fresh signed/endpoint/combined-control trials.
- The analytic derivative retains its sign throughout the approved |a| <= 0.4 interval. Implementation and native validation follow on the experimental branch; no new geometry is accepted at this planning checkpoint.

## 2026-11-04 - Independent input-profile thickness control

- Added a fixed-chord affine thickness map that preserves chordwise coordinates and the sharp guide anchor, scales input-sketch t/c by k_t, and explicitly also scales camber relative to the chord line.
- Converted deformed circular arcs to exact rational quadratic splines; generalized native spline creation and validated all nine native curves at 909 sampled parameters per changed-thickness blade.
- Native/radial gates pass for k_t 0.98 and 1.02 at guide radius 126.5 mm. Preserved the k_t 0.8 native-loft failure and k_t 1.2 outside-envelope rejection; full ranges are not certified.
- The ordinary baseline still matches 21,594 preserved CAD surface samples within approximately 1e-9 mm. A separate rational identity control passes its declared 1e-4 mm representation tolerance (sampled maximum 2.26e-5 mm).
- Generalized radial surface identification and added adaptive knot refinement for inconclusive cases without changing R_max. Retained both initial and refined identity records.
- Required thickness evidence in the candidate gate; 18 automated tests, compilation, native output checks and final-model visual inspection passed. Recorded native mass-query accuracy differences rather than claiming exact volume agreement.
- Closed six idle CAD documents, leaving only the accepted 1.02-thickness model open. Original CAD and main baseline remain preserved. Nonlinear twist, rotor/support checks and CFD remain outstanding.

## 2026-11-04 - Coupled native candidate fits the default envelope

- Built guide radius 126.5 mm, twist 120 degrees and section scale 1.02 together, with dependent pitch 1230 mm and fixed height 410 mm.
- Native rebuild, one-body/zero-fault checks, 303 spline samples and nine transformed connector landmarks passed. Saved and visually inspected the fresh native candidate.
- Conservative outer radius 137.81606408273916 mm fits fixed R_max with 0.15142738878663 mm conservative clearance.
- Added an explicit native-blade-plus-radius candidate gate, including nonzero exit on rejection and source fingerprints.
- Twelve automated tests, compilation and whitespace checks passed. Closed the now-idle baseline document, leaving only the current candidate open and active. Rotor/support/CFD and performance validation remain outstanding.

## 2026-11-04 - Default envelope fixed and idle CAD documents closed

- Adopted the user-requested default enclosure as R_max = 137.9674914715258 mm, with provenance and its included numerical guard recorded.
- Applied it to existing trial bounds in a separate assessment: four radial passes and three outside-envelope rejections, preserving historical inputs.
- Required the fixed limit for new native designs while retaining readability of historical pending-limit records.
- Closed 15 idle SolidWorks documents, including six unsaved generated diagnostics; kept the parameter baseline open and active. Saved CAD and tracked reference files remain preserved.
- Eight design/envelope regression tests and compilation checks passed; this is radial acceptance only, with rotor/support/CFD validation still outstanding.

## 2026-11-04 - First native helical design controls (experimental branch)

- Preserved main and native-loft-baseline-v1; implemented on experiment/helical-design-controls.
- Added a validated design file and dependent placement/pitch rules for guide radius, total twist and uniform section scale. Unsupported thickness, nonlinear-twist and blade-count changes are rejected.
- Rebuilt the baseline and six small one-at-a-time perturbations as single native solids with zero reported faults and matching transformed connector landmarks.
- Rechecked the baseline against 21,594 preserved CAD surface samples (maximum approximately 1e-9 mm).
- Added conservative positive-weight NURBS radial bounds with knot refinement; numerical R_max remains unspecified, so all envelope decisions are pending.
- Preserved the initial strict guide-tolerance rejection; documented the measured native helix approximation and tested a separate 1e-4 mm guide tolerance in fresh runs.
- Seven automated tests, compilation, native output checks and visual inspection of the final trial passed. Full parameter ranges, supports, rotor spacing, CFD and physical performance are not validated.

## 2026-11-04 - Native guided loft baseline reproduced

- Corrected native helix direction and phase using evaluated guide points; the guide meets all three recovered sharp anchors within 6.61e-13 mm.
- Created a fresh three-profile guided loft and checked all nine connector landmarks (maximum error 2.28e-10 mm).
- Rebuilt one native solid with zero reported body faults; saved SLDPRT and IGES under run14 and visually inspected the feature tree/body.
- Compared 21,594 corresponding side-surface samples against the preserved fresh-CAD export: maximum difference 1.0e-9 mm, RMS 1.65e-10 mm. Sampled trim boundaries also pass the 1e-6 mm tolerance.
- Checked closed oriented meshes at two resolutions. At 401 points per patch direction the volume difference is -2.31e-7 mm3; this is a mesh-to-mesh comparison, not an independent native-kernel volume comparison.
- Preserved the tracked reference CAD unchanged. No global Hausdorff bound, CFD, physical validation or parameter-variation feasibility is claimed. Milestone: native-loft-baseline-v1.

## 2026-11-04 - Native three-profile construction verified

- Added a native COM reconstruction runner, bypassing the failing SWB spline dispatch.
- Created and saved three fresh sketches with two arcs and one native cubic B-spline each.
- Compared 303 native spline evaluations with recovered inputs: maximum sampled difference 6.21e-14 mm; datum-plane residuals zero.
- Inspected the native sketch tree and curves; save reported zero errors/warnings. Loft and solid validation remain outstanding.

## 2026-11-04 - Native loft spline failure isolated

- Opened the exact reference part read only without saving it.
- Added spline operation logging and failure-stage reporting to the separate-part macro generator.
- Generated and ran run08: spline data setters pass, but CreateSplinesByEqnParams2 raises error 438.
- Preserved diagnostic inputs, macro and log. Python compilation and generation passed; no loft or solid validation is claimed.

## 2026-11-02 Ã¢â‚¬â€ Dependent three-profile placement rules

- Corrected the guide diameter transcription from 250 to 255 mm after direct native UI reinspection and independent sharp-corner checks. Updated metadata and regenerated reconstruction inputs/outputs without changing blade surface coefficients.
- Identified the shared R100/R170 sharp corner as the guide anchor at heights 0/205/410 mm and global angles 198/136.5/75 degrees.
- Added analytic local profile definitions and placement rules with height, radius, total twist, upper phase and additional profile rotation inputs.
- Verified source DXF round-trips, anchors and rigid shape preservation; generated curve-only twist examples. This does not yet build a new lofted blade solid.
- Identified the 98 mm dimension as D2@Sketch4 but have not decoded its exact native attachment references.
- Recorded a separate DXF-to-finished-loft-section screening discrepancy of approximately 0.23Ã¢â‚¬â€œ0.41 mm. Its cause remains unresolved; profile-placement validation must not be represented as exact reconstruction of the final CAD contours.

## 2026-11-02 Ã¢â‚¬â€ Section-based baseline reconstruction (step 1)

- Added a high-dimensional blade input file containing 13 derived profile stations and the original spline basis, without the original surface control-point arrays.
- Added `build_helical_baseline.py` to recover the control grids by two linear solves and export the isolated baseline blade.
- Checked a separate 3,854-point grid against the fresh native CAD export: maximum numerical difference approximately 3.06e-13 mm.
- Verified closed oriented viewing-mesh topology and matching baseline mesh volume within floating-point rounding.
- Added independent cubic-polynomial recovery and rejection checks for invalid coordinates, translated baseline geometry and unsupported pitch metadata changes.
- This does not recreate the native three-sketch loft algorithm or implement optimiser-ready design controls. Native CAD solid validation remains outstanding.

## 2026-11-02 Ã¢â‚¬â€ Mathematical blade baseline

- Preserved the existing project code, reference CAD, presentations, extraction records and reports in commit d9b5ae4, pushed to GitHub by the user and tagged blade-math-baseline-v1. Earlier artifacts are historical work; they were not all revalidated during repository setup.
- Reproduced one original helical blade using its two extracted bicubic NURBS side surfaces.
- Added `reproduce_blade.py`, standalone equation coefficients, isolated trimmed-surface IGES, STL/OBJ previews and numerical validation.
- Checked 200 surface points against a fresh rebuilt native CAD export: maximum numerical difference approximately 1.73e-13 mm.
- Checked both longitudinal seams, mesh closure/orientation and grid-refinement volume change (approximately 0.02184%). Native IGES solid import/sewing and a rigorous global mesh-deviation bound remain unverified.
- Established a commit-and-push checkpoint workflow for each successful subsequent step.

Native sketch audit: verified sampled top/bottom joining splines against fresh IGES boundaries (maximum 0.000066 mm sampled distance); isolated 0.26-0.41 mm DXF spline discrepancy. DXF placement connector remains provisional; 98 mm attachment and native loft connectors unresolved. See BLADE_CONSTRUCTION_AUDIT.md.
# Native construction dependencies, 2 November 2026

- Resolved all three 98 mm dimensions as sharp-corner to middle spline fit-point distances.
- Extracted native cubic spline coefficients and verified them against independent API curve samples (maximum 8.3e-13 mm).
- Updated profile placement to use native joining splines instead of the discrepant DXF splines.
- Confirmed two-direction Up To Surface arm extrusion, feature parents and auxiliary sketch dependencies.
- Recorded the remaining numerical loft-connector limitation in `reports/helical_baseline/NATIVE_DEPENDENCY_FINDINGS.md`.
# Native anomaly recheck, 2 November 2026

- Recovered all3 native loft connector chains and verified all9 profile landmarks.
- Located the3 internal overlaps at lower arm/blade joints, approximately3.297 mm3 each.
- Confirmed10 native bodies with zero reported faults and12 touching arm interfaces.
- Verified rounded native spline/arc tangency and withdrew the earlier DXF-based smoothness concern.
- Recorded missing equation coupling and arm-sketch placement constraints as remaining parameterisation risks.
`n## 2026-11-02 â€” Proposal parameter update`nUpdated the 13-slide proposal with six design inputs, maximum-envelope constraints, recovered geometry equations and team names. Updated speaker notes, retained 10 CFD cases, checked text capacity and rendered all slides. Git checkpoint pending: session has read-only .git access.
2026-11-02: Corrected height to fixed 410 mm; clarified five-variable design space and fixed outer envelope; updated Morris allocation to 240 + 240 initial designs. Git checkpoint pending.
2026-11-02: Added guide-shape coefficient a to six-variable proposal, corrected varying-pitch explanation and restored 252 Morris + 228 space-filling allocation. Render and package checks completed; Git checkpoint pending due to read-only .git.
2026-11-02: Generated six-panel parameter illustration using native CAD thumbnail as visual reference and added it to slide 2. Text-fit, rendered-slide and package checks completed. Git checkpoint pending due to read-only .git.
2026-11-02: Reworked slide 4 into recovered CAD equations and proposed parametric equations, with explicit ongoing modelling status. Visually checked slide 4 and passed text-capacity and package checks. Git checkpoint pending: read-only .git.
2026-11-02: Prepared three timed speaker scripts, slide cues, handovers and topic-assigned Q&A preparation. Embedded scripts into PPT speaker notes and checked package and notes readback. Git checkpoint pending due to read-only .git.
2026-11-02: Combined the three presentation speeches into a three-page PDF without names or IDs. Preserved slide cues and timing; checked extracted text and page renderings. Git checkpoint pending: read-only .git.
2026-11-02: Created a 25-page workflow learning report covering CAD equations, parametric generation, geometry gates, polars, DMS/AC/LLFVW, objectives, data, Morris, GP/qLogNEHVI, stopping and ten-case CFD. Included an illustrative worked example and explicit unresolved budget/thickness issues. Rendered all pages, checked text boundaries and chapter coverage. Git checkpoint pending due to read-only .git.
2026-11-02: Locked sequential Morris evaluation and sensitivity -> conditional checked CAD defaults -> deduplicated space filling -> restricted Bayesian proposals, preserving historical inputs. Expanded DMS, AC and wake implementations; added Morris example; compressed former slides 9-12 into two pages and defined finalist roles. Delivered 14-slide revision with 506-word notes and 4:50 rehearsal plan. Full two-objective unsteady allocation corrected to 492; final CFD stays 10 cases. Package, text and rendered-slide checks passed. Git checkpoint pending due to read-only .git.
2026-11-02: Added Morris sample-standard-deviation equation to slide 8 with elementary-effect and signed-mean definitions. Visually checked formula, text capacity and package. Git checkpoint pending due to read-only .git.
2026-11-03: Removed annotated TextBox 12 from slide 2, preserving the parameter illustration and fixed-dimension statement. Rendered and checked output; parameter bounds remain under planning. Git checkpoint pending due to read-only .git.
2026-11-03: Added user-approved initial parameter bounds to slide 2 beside the parameter illustration; updated thickness mapping on slide 4 to a baseline-section multiplier k_t. Saved approved bounds and linked them to the locked sampling procedure. Rendered and checked the deck; native geometry feasibility remains unverified. Git checkpoint pending due to read-only .git.
2026-11-03: Removed both annotated bottom notes from slide 2 and added t/c beside thickness k_t. Preserved approved bounds and all other slide content. Rendered and checked output. Git checkpoint pending due to read-only .git.
2026-11-03: Created 21-page Bayesian optimisation learning guide with component input/output contracts, equations, four flowcharts, Pareto illustration, worked example, pseudocode and explicit label-budget gap. Rendered all pages and checked text bounds and chapter coverage. Git checkpoint pending due to read-only .git.
2026-11-03: Inserted the user-provided Bayesian workflow image on slide 11, retaining the batch budget and stopping criteria and updating speaker notes. Rendered and checked delivery; thirteen other slides passed through unchanged. Git checkpoint pending due to read-only .git.

## 2026-11-03 - Presentation footer cleanup and optimiser full forms
- Removed small explanatory bottom footer text across the deck; retained slide numbers, main content and references slide.
- Added L-BFGS-B and qLogNEHVI expansions beneath the slide 11 flowchart.
- Exported 14 slides and rendered all pages; delivery checked. Git checkpoint pending: session has read-only access to .git.


## 2026-11-09 - Experimental dependent intermediate-section definition

- Added exact homogeneous degree elevation and knot compatibility, followed by smoothstep interpolation of rational profile coefficients. Nine dependent sections retain the original three cross-sections within 1e-9 mm in automated checks.
- Added an opt-in native builder path while retaining the legacy default path. Experimental outputs are blocked from the historical candidate gate and require separate finished-body evaluation.
- Fifty-three automated tests pass. This defines an experimental inter-section shape; it does not establish native loft success, equivalence to the historical loft surface or production acceptance.

## 2026-11-09 - Same eleven designs regenerated and checked with intermediate sections

- Corrected opposite top joining-spline direction before coefficient interpolation; preserved original section boundary shapes. All eleven unchanged frozen input sets now create rebuilt, zero-fault single-blade solids with nine dependent sections. Failed preliminary representations and the interrupted pilot are retained separately.
- Added finished-body position/normal checks against the explicit continuous skin and a native 720-direction conservative radius bound. All eleven are rejected by the new fidelity gate; C07 also exceeds the unchanged radial constraint. No experimental blade was promoted or sent through supported-rotor acceptance.
- A 33-section C03 control builds but only reduces maximum sampled skin deviation from 0.742621 to 0.419538 mm; normal deviation remains 23.738 degrees. Its denser evaluation retains samples between input planes.
- Analytic checks identify a further mathematical defect: unconstrained homogeneous coefficient blending does not preserve side-join G1 tangency (sampled mismatches 7.174–9.750 degrees). This experiment requires a tangency-preserving section law before acceptance, independently of native solver fidelity.
- Created an illustrated Markdown report mapping all six parameters and dependent equations to intended geometry, with source profiles, twist, blade repetition, intended skin and measured results. The default-input experimental blade changes native volume by about +9.14%; it is explicitly distinguished from verified baseline reproduction.
- Regression/evidence replay tests pass; original native reference hash remains unchanged. No CFD, physical, structural or full-domain verification claimed.

## 2026-11-09 - Visual before-and-after workflow explanation

- Added a self-contained HTML walkthrough comparing the historical three-profile pipeline with the experimental nine-section workflow. Embedded equation-derived section sketches, highlighted changes and clickable explanations distinguish native construction from acceptance.
- Shows the unchanged inputs, new correspondence/interpolation steps, finished-body and analytic smoothness gates, historical versus experimental outcomes, dense C03 control and next tangency requirement.
- Checked desktop and 390-pixel mobile layout in Chrome; the mobile document has no horizontal overflow. Verified all ten step interactions, including a browser click that updates the selected explanation. No CAD or parameter changes.

## 2026-11-09 - Tangency-preserving intermediate section law

- Added a separate experimental section law that projects joining-spline end handles onto the corresponding arc tangents while retaining handle length and endpoints. This preserves the three original section curves and enforces smooth arc/spline joins between them.
- Checked the default inputs and C03 through the same law at 129 section planes each: reference-curve differences below 1e-9 mm and sampled tangent mismatch below 2e-6 degrees. Fifty-eight tests pass.
- This mathematical checkpoint does not yet establish native CAD construction or finished-body acceptance. The historical and prior experimental laws remain available and unchanged.

## 2026-11-09 - C03/default pair passes corrected direct-surface generation

- Corrected G1 section tangency mathematically, then confirmed that the automatic nine-section loft still misses the intended surfaces for both cases. Preserved those failed native trials and measurements.
- Added an equation-built rational surface backend: six explicit side patches, reference-outline caps, valid sewn OpenCascade solid, STEP import and native SolidWorks regeneration. External Python parameters regenerate imported solids; this is not an editable native guided-loft feature tree.
- Both C03 and default inputs pass unchanged finished-body gates, zero-fault single-solid rebuild, 720-direction fixed-envelope checks, 63 native smooth-edge normal comparisons, and independent off-grid forward/reverse exported-NURBS checks. A second fresh paired run through one command also passes; surface coefficient definitions repeat exactly.
- Preserved the historical baseline and separately regenerated it through the legacy path: 21,594 strict reference samples with maximum difference approximately 1e-9 mm, plus its native/radial acceptance. The new default-input interpolation is explicitly distinguished from historical baseline identity.
- Published the verified models, reproducible one-command runner, pinned optional backend requirements, measurements and verification report. Reopened both uniquely named verified parts with zero faults and unchanged saved fingerprints; user-open prior models were preserved.
- Sixty-one tests pass, including archived gate replay, off-grid surface-equation agreement, deterministic repetition, source-input fingerprints and legacy baseline reproduction. Verification covers this finite single-blade pair; other designs, full rotor/support regeneration, CFD and physical performance remain outside this milestone.

## 2026-11-09 - Remaining nine direct-surface designs regenerated and verified

- Regenerated frozen C01, C02 and C04-C10 through the same direct G1 backend as the verified default/C03 pair. All nine produce rebuilt, zero-fault native solids and pass recorded finished-body fidelity, native smooth-join and independent exported-NURBS checks.
- Eight of the new nine pass every blade gate. C07 is retained as a correct envelope rejection: native radius lower 140.739043218 mm and conservative upper 140.740383965 mm exceed the unchanged 137.967491472 mm limit. No generator or smoothness failure remains in these tested inputs.
- Published per-case native/STEP/IGES models, fingerprints, full measurements, logs and a combined eleven-case Markdown/JSON/CSV index. The complete finite study has ten accepted blades and one valid but outside-envelope blade; previous pair outputs and the historical baseline remain unchanged.
- Sixty-three tests pass, including new nine-case artifact/input fingerprint checks, recorded-gate replay and explicit preservation of the C07 rejection. New full rotors/supports, CFD, structural performance and full-domain feasibility are outside this single-blade milestone.

## 2026-11-09 - Direct-surface blade authorization for downstream rotor generation

- Added a typed downstream source gate binding native validity, finished-body accuracy, native smooth joins, independent exported-surface verification, equation fitting and fixed-envelope checks to saved fingerprints.
- The existing rotor builder now consumes that explicit gate for direct G1 sources while retaining legacy candidate handling. Direct native files use their unique run names to avoid CAD title conflicts; CAD tools attach through the existing application dispatch.
- All ten accepted blades pass authorization; C07 is explicitly prevented from advancing. Sixty-five tests pass. Full rotor/support verification has not yet been established by this compatibility checkpoint.

## 2026-11-09 - Default/C03 direct-G1 supported rotors pass

- Default (three blades) and C03 (two blades) pass native rotor copying/spacing and regenerated support checks: 17 valid solids total, 66 tested body pairs without positive-volume overlap, 20 intended interfaces and 2,020 sampled coverage points.
- Whole-model native envelopes, arm-to-hub/blade contact and temporary unions, two-level projected-area convergence and sampled coverage all pass. Added unique supported-part filenames plus read-back native dimensions and volume; full height is 560 mm including the preserved shaft extension.
- Added serial stage orchestration preserving failed diagnostics, user-open documents, native reference hashes and CAD automation state. Sixty-seven tests pass, including saved coverage-mesh/contact replay.
- This paired checkpoint verifies finite native multibody geometry, not historical joint identity, structural bonding, CFD or physical performance. The remaining eight accepted blades are next.

## 2026-11-09 - All ten accepted direct-G1 designs complete supported-rotor verification

- Completed the remaining eight accepted designs after the verified default/C03 pair. All ten pass native rotor spacing, regenerated support contact/temporary unions, body nonoverlap, sampled interface coverage and complete-model enclosure.
- Recorded 103 valid native solids, 501 body-pair nonoverlap checks, 35 blade-spacing pairs, 124 intended interfaces and 12,524 retained contact samples. C07 remains excluded at the source blade envelope gate.
- Published a ten-model native comparison with exact read-back axis extrema, minimum blade spacing, summed solid volume, conservative radial clearance and uniquely named SolidWorks multibody parts. Overall height is 560 mm including the unchanged shaft extension. Original and inspection native references remain byte-identical.
- Seventy tests pass, including replay of all remaining mesh/contact evidence and source/artifact fingerprints. Opened the complete default and C03 models for review, closing only unmodified generated blade views.
- This is a finite geometric milestone, not a mated-assembly, manufacturing-fit, structural-bonding, CFD or physical-performance certification.

## 2026-11-09 - Proposed low-level CFD evaluator implementation plan

- Documented a solver-adapter pipeline from accepted supported CAD to CFD analysis geometry, fluid domains, mesh, transient runs, convergence assessment, torque/power metrics and a provenance registry. No CFD solver or case has been executed.
- Kept the current six-parameter geometry contract and explicitly separated proposed operating/normalization assumptions from validated geometry. The prior blueprint's nominal wind/air conditions are provisional pilot inputs, not measurements or current solver validation.
- Recorded the capability gate: ANSYS Student v241 folders exist but a working Fluent executable/license has not been established; PyFluent is absent and an OpenFOAM runtime is not established. Solver/version-specific automation must be demonstrated before release.
- Made the CAD phase/sign conversion explicit: positive X-to-Z phase corresponds to negative-Y angular velocity, so driving torque is -M_y for that convention. Planned deterministic sign/unit tests, mesh/time/domain sensitivity and physics benchmarks before fleet CFD.
- Proposed staged release: default pilot, C03/four-blade controls, then ten matched one-point cases and a later six-condition campaign. Numerical convergence and experimental validation remain separate statuses.

## 2026-11-09 - Immediate evaluator tier clarified: DMS, AC and unsteady wake

- Corrected planning scope to the previously discussed reduced-order aerodynamic evaluators: corrected DMS, independent actuator cylinder and a demonstrated 3D unsteady-wake route. The full-CFD plan is retained for later verification.
- Prioritized an aerodynamic station/frame contract and credible polars for the actual recovered section shapes, followed by a shared force/torque kernel, DMS and AC benchmarks, and LLFVW assessment for helix effects and ripple.
- Documented the matched 24-point steady sweep: ten designs produce 240 DMS plus 240 AC operating evaluations after pilot release. No solver implementation, polar generation or aerodynamic case has yet been executed.
- Separated steady azimuthal diagnostics from validated transient ripple and documented geometry-dependent support-loss/applicability requirements before optimization.

## 2026-11-15 - Bounded-CFL E387 restart diagnostic

- Compared the archived E387 transition case with a bounded adaptive schedule (CFL minimum 1, maximum 40, growth factor 1.2) from the identical 5,004-update restart. The average CFL rose to about 25.4 and remained there over the 301-update pilot; the unchanged numerical gate failed.
- Continued the bounded run for 1,001 updates from its saved restart. Transition log10 RMS improved only from about -2.523 to -2.549; density remained near -11.2 and drag mean drift remained above the existing 0.1% criterion. No qualified polar or design metric was promoted.
- Preserved both isolated runs and provenance under `output/su2_cfl_bounded/20261115/` and `output/su2_continuation/20261115/`. The next diagnostic should isolate linear-solver iteration effort with the bounded CFL schedule fixed.
- Tested `LINEAR_SOLVER_ITER=10` against 5 from the same 5,004-update restart with the bounded CFL schedule fixed. The displayed transition solve remained at two iterations in both forks, showing the cap was not binding; the cap-10 run reached CFL about 40 but had worse force stationarity and still failed all residual qualification.

## 2026-11-15 - E387 transition residual stall audited

- Audited the bounded-CFL, continuation, and matched linear-iteration histories. The saved LM_2 history residual is the dominant stall, density residual also misses the existing project screen, and the transition linear-solver iteration cap was not binding.
- Recorded that the current force/residual thresholds are local screening policy whose benchmark and uncertainty rationale still needs validation. No threshold was relaxed and no failed run was promoted to a polar.
- Added byte-preserving Git attributes for bounded-CFL solver evidence and retained the exact mesh hash recorded by the run manifests.


## 2026-11-15 - E387 NASA benchmark setup audit

- Audited the SU2 tutorial case against the preserved NASA TM 4062 near-2-degree measurements and the SU2 transition V&V/setup references. Logged the close Re/Mach match plus unresolved incidence, chord scaling, turbulence/viscosity-ratio, gradient-scheme, airfoil-geometry and mesh-sensitivity differences.
- Compared the latest unconverged diagnostic means with the nearest NASA measured point for triage only; no coefficients were qualified and no solver input or convergence gate was changed.
- Recorded the ordered setup-matching and validation work before another numerical-parameter sweep.


## 2026-11-15 - Evidence-based project status repair

- Replayed both archived bounded-CFL logs: 31 displayed samples each; update-50 CFL is 25.393 for cap five and 39.993 for cap ten. Corrected the contradictory report and limited the cap inference to sampled transition solves.
- Withdrew the unverified aerodynamic-chord/Reynolds-error inference from the X extent and separated numerical diagnosis from experimental matching.
- Added plans/CURRENT_PROJECT_STATUS.md and an executable log replay with hash-bound JSON evidence. Preserved the untracked historical handoff and unrelated work. No new CFD or physical validation was performed.


## 2026-11-15 - Fixed-CFL E387 repeatability and restart comparison

- Two 40-update single-thread runs from the identical archived checkpoint have identical saved force/residual histories and solution fields. A 20+20 split reproduces the continuous tail to history precision; transition fields match exactly and the largest field relative L2 difference is approximately 6.15e-18.
- Added a pinned executable/mesh/input campaign, source-defined LM field mapping and binary-layout checks, and archived input/output states. This is short fixed-CFL numerical reproducibility only, not adaptive restart or aerodynamic validation.


## 2026-11-15 - Coupled linear effort isolated at fixed CFL

- Matched 101-update cap-five/cap-ten forks at fixed CFL 25.393 show the flow solve reaches both caps, while turbulence/transition use three iterations. Flow linear residual improves from about -2.96 to -5.45 but the outer transition residual is essentially unchanged. The active flow cap is not established as the transition-stall cause.
- Added explicit diagnostic history groups without changing legacy wrapper defaults, archived all-system histories and immutable inputs, and passed 25 focused SU2 tests. No converged polar or rotor performance was released.


## 2026-11-15 - Fixed-step transition pilot and scalar CFL source audit

- Compared fixed CFL 25.393 and 100 at cap 20 from matched starts. The lower-CFL flow solve reaches its linear target in 12 iterations; the higher-CFL solve hits cap 20 throughout. Transition residual decay is not a sustained high-CFL success, and drag keeps drifting.
- Recorded a version-pinned source hypothesis: LM local CFL initializes from the configured value while the inspected adaptive loop updates flow/turbulence/species; scalar time steps use the scalar/flow CFL ratio. Runtime defect and binary/source identity are not asserted.
- Preserved failures and source excerpts, inspected a four-panel chart, and passed 26 focused SU2 tests. The next short high-CFL follow-up changes only linear cap; no polar qualification is claimed.


## 2026-11-15 - High-CFL linear target resolved without curing outer behavior

- Repeated the matched 21-update CFL-100 prefix with cap 40. Flow uses 26 iterations and reaches its linear tolerance at every update; outer transition residual differences from cap 20 are below 2.6e-8 log units. The flow cap is not supported as the observed transition-stall cause in this prefix.
- Verified matching case options and source fingerprints with 27 focused SU2 tests. Selected resolved fixed CFL 25.393 for the next bounded longer-window assessment; physical/aerodynamic gates remain closed.


## 2026-11-15 - Resolved-inner-solve continuation rejects nonlinear acceptance

- Completed 301 fixed-CFL continuation updates, 402 in the fixed-step series. All flow, turbulence and transition inner solves reach their configured targets; drag window drift remains 0.3957%, density log RMS about -11.207 and worst transition log RMS about -3.585. The unchanged outer screen fails.
- Transition state fields change by approximately 4.33% and 5.06% relative L2 across the block. Recorded state evolution, hashes, full histories and inspected chart; no coefficient or actual-design eligibility was promoted.
- Updated the current roadmap with verified pushed milestones and the unresolved nonlinear gate. Further work must test a distinct hypothesis rather than continue the same schedule indefinitely.


## 2026-11-15 - Matched weighted-least-squares gradient sensitivity

- Completed 301 updates from the identical fixed-step control checkpoint with NUM_METHOD_GRAD as the only changed case option. WLS affects reconstruction and viscous/source gradients; other physical/numerical settings are held fixed.
- All inner linear targets are met, but drag drift remains 0.3795%, worst density log RMS -11.005 and worst transition log RMS -3.454. The nonlinear history screen still fails; no general method-accuracy verdict or polar promotion is made.
- Passed 29 focused SU2 tests, inspected the matched history chart, and retained exact inputs, checkpoints and run logs. Next localize the residual concentration and inspect corresponding mesh metrics.


## 2026-11-15 - Residual hotspots localized downstream with mesh screen

- Exported a separate one-update WLS probe and verified pointwise residual RMS against history to less than 5e-9 log units. About 99.2% of transition-Reynolds squared residual lies downstream of X=1.2; its maximum is near X=4.96.
- Normalized the consistently clockwise quad winding before corner-quality checks. All 146,672 quads have positive normalized corner metrics; minimum 0.71968. Dominant hotspot cells are geometrically regular under this screen, which does not establish CFD mesh independence.
- Retained lossless compressed volume evidence and source hashes, inspected residual maps, and passed 31 focused SU2 tests. Global and actual-design release gates remain closed; next assess regional transport/state evolution alongside force drift.


## 2026-11-15 - Regional transition transport evolution quantified

- Compared paired one-update volume exports separated by exactly 100 unchanged fixed-step updates. Downstream transition-Reynolds RMS falls 46.6%; its squared-residual centroid shifts from X=8.04 to 18.93, supporting an evolving downstream concentration rather than a fixed dominant bad cell.
- Near-airfoil transition states still change about 1.5%, and drag endpoint change is -0.2539%. These are finite-interval diagnostics, not the existing three-window acceptance statistic or errors against an exact solution. No release gate was relaxed.
- Verified initial-probe alignment, immutable committed baseline identity and lossless endpoint exports; 33 focused SU2 tests pass and the regional plot was inspected. Further regional/near-wall/force stabilization and independent mesh/domain/physical validation remain required.


## 2026-11-15 - User approved DMS plus unsteady-wake scope; AC deferred

- Updated active plans to prioritize credible actual-section polars, DMS mean power, a demonstrated unsteady wake route for helix/torque histories, and selected CFD verification. AC is optional future work and is not a current gate.
- Removed the active AC case budget and three-evaluator fusion requirement. The provisional ten-design steady sweep is 240 DMS operating evaluations. Ripple optimization requires qualified unsteady labels during a search or refinement stage.
- This scope decision does not qualify the existing aerodynamic data; resume regional, near-airfoil and force stabilization at the saved WLS checkpoint.


## 2026-11-15 - E387 wall/regional stabilization assessment completed

- Retained a 300-update fixed-physics interval and independent wall/volume probes separated by 300 updates. All inner targets pass; outer drag/moment/residual screens fail.
- Wall intermittency changes 19.19% in relative L2 and near-airfoil transition states about 3.3%; remaining evolution is not downstream-only. No polar or CAD-performance qualification.
- 35 SU2 tests pass; controls, probe alignment, source/export hashes and assessment replay checked; both figures inspected. Next recover/match benchmark definition before further qualification. AC remains deferred.


## 2026-11-15 - NASA E387 reference geometry recovered

- Transcribed and visually checked all 57 Table I design/measured coordinates at the reported span station, preserving PDF/table hashes and five-place precision. Design/measured trailing-edge gaps are 0.00166c/0.00245c.
- Added replayable nominal-coordinate mesh overlay and explicit matching limitations; source/coordinate-contract test passes, overlay inspected. No fitted chord, automatic rescaling, CFD change or aerodynamic validation claimed.


## 2026-11-15 - Tutorial E387 cap/chord and coefficient references audited

- Reconstructed the discrete nine-segment straight cap and sampled nose-to-midpoint chord: gap/chord=0.000432889, substantially below NASA finite-edge table values. Original continuous geometry and intended scaling remain unproven.
- Pinned SU2 source and dual-normal replay explain auto force area=0.994034 separately from Reynolds/moment lengths=1. Preserved source inventory/excerpts, measurements and inspected construction/TE zoom.
- 40 focused SU2/E387 tests pass, including analytic chord, frame/scale/reversal checks and mesh/log replay. No solver/CAD changes or aerodynamic qualification. Next prepare a separate matched reference geometry rather than silently changing the tutorial.


## 2026-11-15 - Separate NASA reference contour candidates prepared

- Built design/measured Table I contours with explicit distance/centripetal PCHIP choices and preserved finite edges/printed knots. Retained all four alternatives and explicit nominal reference frame; no tutorial/CAD/solver changes.
- Verified closure, ordered branches, noncrossing polygon thickness, knot interpolation, sampling-area refinement and export hash/replay; 43 focused SU2/E387 tests pass. Inspected full/LE/TE figure. Geometry-only milestone; no mesh/polar or aerodynamic qualification.
- Next prepare a separately identified boundary-layer mesh; measured/distance is the proposed nominal measured-station reconstruction, with alternatives retained for sensitivity.


## 2026-11-15 - Measured E387 boundary-layer mesh development milestone

- Selected pilot16 passes declared geometry/quality targets: 252226 cells, min normalized corner quality 0.2021, first height about 1e-5, sampled wall/reference distance 2.03e-6 chord. No CFD/polar qualification.
- Detected local 801-point export linearization error about 1.3e-4 chord despite small area error; used a refined evaluation of the unchanged PCHIP equation. Preserved 16 meshing attempts, failed evidence, corrected winding checks, tool/input identities and compressed native meshes.
- 47 focused SU2/E387 checks pass; final mesh figure inspected. Next perform bounded solver import, then convergence/mesh/domain/inflow/physical qualification. CAD and tutorial preserved; AC deferred.


## 2026-11-15 - Pinned SU2 import of measured-reference mesh verified

- After mesh checkpoint 0959498 was pushed and verified, pilot16 completed a fresh one-update SU2 8.6.0 run with both marker groups and finite history/wall export. Export coordinates agree with mesh to about 5e-8.
- Recorded explicit nominal reference/inflow assumptions, routine boundary-line reorientation, nonapplicable diagnostic warnings and unconverged startup y+ about 1.414. No polar, physical or CAD-performance qualification.
- 49 focused SU2/E387 checks pass; gated importer refuses ineligible meshes. Next run a bounded convergence block with restart and complete residual/force/wall diagnostics, then qualify mesh/domain/inflow and experimental comparison.


## 2026-11-15 - First measured-reference convergence block and restart load checked

- Completed 301 fresh fixed-CFL=1 updates on pilot16 with unchanged physics/mesh and exact first-history alignment to the import probe. Retained complete histories, wall export and finite 175775-point ten-field native checkpoint.
- Existing force/residual screen fails; transition residual grows late despite zero inner target misses. Endpoint max y+ about 0.788 does not qualify the unconverged wall solution. No polar/CAD performance released.
- Isolated one-update restart probe loads the preserved endpoint and completes; source hash unchanged. Main count301 remains separate from probe count302; continuous-trajectory equivalence not claimed.
- 52 focused SU2/E387 checks pass and history/wall figures inspected. Next diagnose numerical stability with a controlled continuation comparison; no acceptance criteria relaxed and AC remains deferred.


## 2026-11-15 - Matched-start measured E387 CFL sensitivity completed

- Ran sequential 100-update CFL1 and CFL0.25 forks from the exact preserved 301-update endpoint; paired configs differ only in CFL_NUMBER, with physical/mesh/tool identities fixed. All inner targets pass, but density and transition-Re residuals grow in both.
- At nominal sum(CFL)=25, force differences are at most about 0.0041%; smaller changes per update largely reflect slower advancement, not a demonstrated cure. The auxiliary budget is not physical time; no setting or polar promoted.
- 54 focused SU2/E387 checks pass and full/budget plots inspected. Source preserved; complete histories, inputs, finite endpoints and wall exports retained. Next localize residuals on the new hybrid mesh rather than transfer the old tutorial conclusion or repeat blind CFL/cap sweeps. AC deferred.


## 2026-11-15 - New hybrid-mesh residual localization verified

- After CFL comparison checkpoint 3dbed3f was pushed and verified, exported a separate one-update volume probe from the preserved CFL1 endpoint401. Unique mesh mapping and raw field/history RMS agreement within 4.5e-9 log units verified.
- Transition-Re squared-residual share is 50.22% upstream, 41.49% downstream and 0.00862% near the airfoil. Density maxima are also remote; incident cells have positive regular corner metrics. Raw shares are not volume-normalized physical error or a near-wall release gate.
- 58 focused SU2/E387 checks pass and residual maps inspected. Preserved source/checkpoint and lossless volume/mesh exports. Sparse unconverged turbulence ratios recorded without inflow matching claims. Next examine control-volume scaling and regional state evolution before another repair; no polar/physical promotion and AC remains deferred.


## 2026-11-16 - Residual scaling and median-dual area audit completed

- Audited pinned SU2 source for raw RHS/RMS and median-dual geometry; reconstructed positive nodal areas with exact primal/dual total conservation and >11-order area range. No new CFD, input or mesh changes.
- Area-weighted residual-per-area measure is 99.95% near-airfoil for density and 99.96% for intermittency, versus remote dominance in raw RMS; transition-Re near share is 16.50%. Raw shares stay correct, but an outer-only diagnosis is unsupported. No convergence threshold or polar gate relaxed.
- 61 focused SU2/E387 tests pass; analytic partitions, weighting, conservation and source identities retained; norm figure inspected. Next compare saved301/401 regional states on identical coordinates. AC deferred.


## 2026-11-16 - Saved-state regional and wall evolution verified

- After scaling checkpoint7345034 was pushed and verified, compared saved301/401 native states with exact coordinate order, source/config lineage and audited nodal-area mapping. No new CFD or inputs changed.
- Near-airfoil area-weighted velocity/intermittency/transition-Re changes are6.92%/5.67%/8.29%; wall Cp changes61.24% and Cf14.83%. These are changes between unqualified states, not experimental errors. Near-wall convergence cannot be inferred from remote raw RMS dominance.
- 63 focused SU2/E387 checks pass; guarded replay reproduces the report exactly and figure inspected. Next bounded acceleration/initialization hypothesis must keep controls and existing gates. No polar promotion; AC deferred.


## 2026-11-16 - Conservative fixed-CFL2 acceleration trial completed

- Reused the immutable exact-start CFL1 control and ran one100-update CFL2 fork; effective configs differ only in CFL_NUMBER. All inner targets, finite-state and recorded sign checks pass.
- Candidate50/control100 force histories agree closely at nominal sum(CFL)=100; that is not physical-time or fixed-accuracy equivalence. Histories remain oscillatory/insufficient for qualification; no solver repair or polar promoted.
- 65 focused SU2/E387 tests pass and plot inspected; source/control hashes preserved. After checkpoint, run a separate301-update unchanged-CFL2 block against existing acceptance criteria, with wall/state diagnostics. AC deferred.


## 2026-11-16 - Bounded CFL2 continuation assessed; qualification remains blocked

- Completed301 unchanged-CFL2 updates from protected checkpoint401; effective case differs only in ITER. Full history, wall fields, compressed mesh and native restart inputs/outputs retained.
- Original three100-window screen FAILS all force/residual checks; worst final density logRMS -6.28283 and transition -0.62065. All inner targets/sign checks pass but wall Cp/Cf change132.03%/35.44%; no physical coefficients released.
- Four focused acceleration/continuation tests pass; source/input/mesh hashes and full policy/endpoint/wall replay checked, figure inspected. Next diagnose startup/initialization versus persistent nonlinear conditioning with a declared matched-start study; cause not established.


## 2026-11-16 - Pinned low-Mach preconditioner source audit

- Archived v8.6.0 source URLs, hashes and excerpts: LOW_MACH_PREC default false, inspected implicit diagonal activation and exact local-Mach parameter formula. Case identity and source assertions checked.
- Declared one100-update matched NO/YES trial from checkpoint702 at unchanged CFL2 and physical inputs. No cause or aerodynamic qualification inferred from the audit; original gates unchanged.


## 2026-11-16 - Matched low-Mach preconditioning trial retained

- Ran100-update NO/YES forks from identical702-update checkpoint; only LOW_MACH_PREC differs. Full finite states, histories, wall exports and compressed inputs retained.
- OFF flow targets pass100/100; ON misses100/100 at cap20. Lower ON density RMS does not overcome force/transition failures and under-solved flow systems. No setting/polar promoted; source preserved.
- Two focused identity/option/history/checkpoint/wall replay tests pass and comparison figure inspected. Next bounded five-update ON cap80 probe tests inner-target recovery before longer runs.


## 2026-11-16 - Five-update preconditioned linear budget probe

- Matched702-state ON cap80 probe completes five updates; only cap20->80 and bounded ITER100->5 differ. All flow/turbulence/transition targets pass; flow needs58-68 iterations and endpoint is finite.
- Large force excursions persist with recovered inner targets. This resolves short-interval budget sufficiency, not nonlinear convergence, causality or physical validation. Original history gates remain unchanged.
- Three focused low-Mach comparison/probe tests pass, including full matched-record/source/config/checkpoint replay and false release flags. Full inputs/outputs retained. Next separately bounded longer study must verify target attainment throughout and apply the original history policy.


## 2026-11-16 - Four-thread replay checked before longer cap80 study

- Identical five-update cap80 start/options replayed on four threads. Finite endpoint and faster recorded compute time, but4/5 flow targets missed and field/force differences exceed predeclared tolerances. Execution gate FAILS; retain one thread.
- Source/input/config/mesh identities and declared selection logic checked by one focused test. Full evidence retained; no physical/cause inference or post-hoc threshold change.


## 2026-11-16 - Long serial cap80 preconditioned trial assessed

- Completed301 unchanged serial cap80/CFL2/preconditioned updates from707 to1008,44.53min wall time. All301 flow/turbulence/transition inner targets pass; flow effort46-61 iterations and finite native endpoint/sign checks pass.
- Original three100-window force/residual screen FAILS despite visible damping. Final100 CL absolute span1.86190; worst density logRMS -8.52237, intermittency -4.82393, transition-Re -1.55743. No coefficients or actual-design labels released.
- Two focused stop-rule/archived-identity/history/checkpoint/wall replay tests pass; full/final-window plots inspected, protected inputs preserved and evidence retained. Initial/final wall change is not a late-window stability test. Next bounded continuation keeps settings fixed and retains intermediate native/wall checkpoints with verified restart/output handling.


## 2026-11-16 - Numbered checkpoint I/O verified before continuation

- Matched serial three-update control/numbered-output runs from1008 produce exact histories/native endpoint fields/wall data and endpoint file hashes; all inner targets pass. Only output frequency/overwrite flags differ.
- Pinned source audit and observed suffix1/2 mapping verify2/3 completed updates. Next continuous301-step output frequency100 retains states/walls at101/201/301 updates for final100 wall evolution, without split-restart assumptions.
- Two focused identity/output-only/exact-data/counter tests pass; source preserved and all physical/polar flags remain false.


## 2026-11-16 - Automatic history guard verified before checkpointed trial

- Optional runner callback polls its owned child and terminates on declared history failure. Stop/error/nonfinite metadata prevent success promotion and retain raw evidence; unguarded path preserved.
-37 focused SU2/backend tests pass, including guarded termination/success-banner rejection and nonfinite failure-record retention. Guarded E387 three-update replay exactly matches saved histories/native/wall endpoint hashes;11 guard polls, no stop.
- Source and physical settings preserved; no aerodynamic qualification. Next continuous301-step numbered-output trial uses this automatic guard.


## 2026-11-16 - Continuous checkpointed continuation measures late wall evolution

- Completed301 serial cap80/CFL2/preconditioned updates from1008 to1309 in27.10min. Only verified output settings differ; numbered native/wall pairs retained at101/201/301 completed updates with no intermediate restarts.
- All301 inner targets pass (flow32-50 iterations); all three native states finite/limited signs pass, final numbered/base hashes match. Original force/residual screen FAILS. Final100 wall changes: Cp3.243%, vector Cf5.219%, intermittency4.608%, y+2.647%; no physical/polar labels released.
- Four checkpoint policy/continuation tests pass; hashes, counter mapping, original policy/targets and both actual100-update wall comparisons replayed; full/final-window plots inspected. Next source-backed investigation of slow coupled settling precedes any further long extension; no root cause or new setting inferred.


## 2026-11-16 - Shared SST/LM scalar-step source audit

- Traced pinned v8.6.0 class chain, both local-CFL constructors and inherited dt ratio/implicit diagonal. Current fixed-flow-CFL case uses scalar factor1; factor affects BOTH SST and LM. Prior scalar/LM source hashes match.
- Case identity/class-chain/formula checks pass. Declared matched100-update factor1/2 forks from1309 with flowCFL2/cap80/tolerance/physics fixed and automatic guards. Runtime acceptance/acceleration/physical accuracy not established by source audit.


## 2026-11-16 - Matched scalar-step comparison completed with verified timeout recovery

- Preserved original control timeout after 88 finite records. Reran only that control with the same 100-update case/input and a larger execution budget; all 88 earlier numeric records reproduce exactly. Reused the completed candidate unchanged by hashes; no adverse numerical outcome was resampled.
- Both complete factor-1/2 branches from 1309 meet all inner targets and finite/sign checks. Factor 2 reduces scalar residual measures but force traces differ by at most CL 3.20e-8/CD 1.13e-8/CMz 1.712e-8; source-to-end wall Cf still changes 4.824%. No setting/polar promoted and original three-window gate unchanged.
- Five focused provenance/identity/replay/endpoint/wall/force-component tests pass; comparison figure inspected. Friction is about 91% of reported unconverged drag. Next near-wall velocity/shear/scaling and flow-step/conditioning audit precedes another long run. Raw audit/output bytes referenced by hashes retained.

## 2026-11-17 - E387 saved-state near-wall audit

- Added read-only reference, no-slip, pressure quadrature, Sutherland viscosity and topology-based first-layer diagnostics at lineage 1409; retained pinned tagged-source excerpts and an inspected comparison figure.
- Two focused tests pass; source checkpoints unchanged. Re recovers 200000 and pressure coefficient reintegration differs by less than 4.45e-7. First-layer shear estimates agree closely with exported tangential Cf.
- Internal consistency only: no new solve, physical validation, qualified polar or optimization release. Next audit flow pseudo-time/conditioning before a bounded CFL trial.

## 2026-11-17 - Flow pseudo-time source audit

- Verified two tagged SU2 source hashes and saved-state options/hashes; archived time-step and implicit-diagonal excerpts.
- Registered a guarded 20-update warm-start CFL 2 versus 5 probe from lineage 1409, holding physics, scalar ratio, tolerance and cap fixed. No solver run or physical qualification in this checkpoint.

## 2026-11-17 - Matched warm-start flow-CFL probe

- Completed registered 20-update CFL 2/5 branches from identical state 1409, with zero inner-target misses, finite/sign endpoints, verified lineage 1429 mapping and unchanged protected source hashes.
- CFL 5 requires 39-40 flow iterations versus 32, costs 139.28 versus 111.27 seconds, and gives larger wall evolution but higher residual levels. No convergence speedup or physical accuracy established; no setting/coefficient promoted.
- Two paired-provenance/release tests, two backend tests and two guard tests pass; comparison plot inspected. Original three-window acceptance remains unavailable for these short branches.

## 2026-11-17 - Register continuous matched CFL comparison

- Prepared fixed CFL 2 and 5, 301-update branches from identical protected state 1409, preserving physics/targets and three numbered checkpoints at local indices 100/200/300. Two configuration/negative-input tests pass.
- Independent one-thread branches may run concurrently; timing will not establish serial speedup. Require exact 20-update pilot history reproduction and original three-window assessment. No solver result or physical promotion at registration.

## 2026-11-18 - Preserve interrupted matched301 attempt

- On resuming, no live solver/Python process or completion metadata was present; retained histories have 80/64 finite records, zero inner misses, exact pilot prefixes and no numbered restart. Cause unknown.
- Preserved and hashed interrupted evidence and protected source identities. Recovery will restart both registered branches from common state 1409 with unchanged settings and verify all available history prefixes. No CFD convergence or physical release.

## 2026-11-18 - Register exact-replay recovery of matched301

- Verified all archived interrupted artifacts and prepared fresh branches from common protected state 1409 with unchanged 301-update budgets, physics, numerical settings and guards.
- Recovery pins the interrupted evidence and requires exact replay of all 80/64 available records. Two configuration/negative-input tests pass. No new solver result or physical release in this checkpoint.

## 2026-11-18 - Preserve first matched recovery checkpoints

- Verified finite/sign native and wall checkpoints at101 updates (lineage1510) for both branches and froze their first101 history records, all meeting inner targets. Protected sources unchanged.
- Backed up immutable first-window evidence while continuous301-update runs proceed. No convergence or physical/polar qualification.

## 2026-11-18 - Preserve second matched recovery checkpoints

- Verified finite/sign native and wall checkpoints at201 updates (lineage1610) in both branches; froze201 records with zero inner misses and exact preserved first101 prefixes/checkpoints.
- Recorded direct101-to-201 wall-field evolution, protected source hashes and active-run status. No three-window convergence or physical/polar release.

## 2026-11-18 - Complete controlled matched301 comparison

- Both301-update recovery branches complete with zero inner misses, finite/sign checkpoints, exact80/64 interrupted-prefix and20-pilot replays, unchanged sources and matching base/numbered endpoints. Four focused tests pass; history and wall figures inspected.
- Both FAIL original force/density/transition convergence. Final100 Cf changes3.938%/7.841%; drag spans3.496%/7.309% versus0.1%. No setting/coefficient/polar promoted; concurrent timing is not serial speedup.
- Next localize final100 state evolution using retained native fields before another repair hypothesis.

## 2026-11-18 - Localize final100 saved-state evolution

- Added read-only regional analysis of both verified201-to-301 native pairs using pinned mesh/nodal-area identities; source fields unchanged. Four partition/provenance/norm-share tests pass; regional plot inspected.
- Near-airfoil transition-Re changes2.566%/5.412%; downstream contains most area-weighted squared gamma/transition-Re change. Regional relative norms and domain shares differ and do not identify residuals or a cause.
- Next target a documented spatial residual export at retained endpoints before a repair hypothesis. No new CFD, physical validation or optimization-label release.

## 2026-11-18 - Endpoint spatial residual audit

- Exported one isolated update per protected1710 endpoint; all six raw density/transition RMS reconstructions match probe history within6.85e-9 log units. Original sources unchanged.
- Archived five pinned tagged-source traces of stored RHS/RMS/output stages. Downstream contributes97-98% of raw intermittency and84-95% of raw transition-Re squared residual; alternative area normalizations emphasize near-airfoil nodes and do not replace acceptance gates.
- Three focused tests pass; plot inspected. Next bounded shared scalar1/4 relaxation test, no physical/polar promotion.

## 2026-11-18 - Register shared scalar1/4 probe

- Prepared two20-update branches from identical CFL2 state1710, varying only shared SST/LM scalar factor1/4 while preserving flow CFL2, physics, inner targets and guard.
- Two configuration/negative-input tests pass. Source/audit/mesh/binary and one-update control-prefix identities pinned. No solver result or physical promotion at registration.

## 2026-11-18 - Verify shared scalar1/4 matched probe

- Both20-update branches from state1710 complete with zero inner misses, finite/sign endpoints at1730, unchanged sources and exact one-update control replay. Four focused tests pass; plot inspected.
- Factor4 lowers final-ten transition-Re logRMS by0.23235, but maximum force-trace differences remain2.30e-8 or less; wall Cf evolution nearly identical. Ending residual location not measured in this short trial.
- No numerical setting, polar or physical label promoted. Next audit local flow update/initialization diagnostics for persistent force drift.

## 2026-11-18 - Register flow update-limit/local-time probe

- Pinned five official tagged source files tracing default MAX_UPDATE_FLOW0.2, update-limiting algorithm and runtime TIMESTEP output fields.
- Prepared matched3-update limits0.2/1.0 from common control state1730, identical physics/CFL/targets/output policy; two configuration/negative-input tests pass. No CFD result or physical promotion at registration.

## 2026-11-18 - Verify local pseudo-time and flow update-limit result

- Matched3-update limits0.2/1.0 from state1730 complete with zero inner misses, finite/sign endpoints at1733 and exactly equal histories/native/wall endpoints; sources preserved. No evidence that raising this limit helps this bounded trajectory.
- Runtime TIMESTEP confirms wall median flow dt4.974e-6 and SST/flow dt ratio1 for factor1; extrema match history within4.0e-7 relative. Six topology-matched first-layer samples document continuing near-wall evolution without inferring thickness, physical time or a cause.
- Four focused tests pass; plot inspected. Next spectral-restriction/implicit-update audit; no convergence or physical/polar promotion.

## 2026-11-18 - Reconstruct active local pseudo-time restrictions

- Read-only source-derived median-dual/spectral reconstruction matches all175775 runtime steps within1e-5 relative; maximum9.828e-6 and wall maximum4.067e-7. Seven pinned source excerpts archived.
- Reconstructed convective/acoustic branch selected everywhere; viscous/convective dt ratio at least1.1559 globally and1.2761 on wall. Wall acoustic share at least99.9465%. This does not establish a nonlinear convergence cause or physical error.
- Five analytic/provenance tests pass and plot inspected. Next bounded matched CFL2/20 feasibility test, with unchanged targets/guards and no physical promotion.

## 2026-11-18 - Register acoustic-CFL headroom test

- Following verified acoustic/convective step selection, prepared10-update CFL2/20 branches from identical state1733 with unchanged physics, scalar factor1, cap80, tolerance1e-6 and history guard.
- Two configuration/negative-input tests pass; source/audit/mesh/binary identities pinned. Any inner miss or invalid endpoint rejects numerical feasibility. No new CFD result or physical promotion at registration.

## 2026-11-18 - Verify bounded CFL20 numerical feasibility

- Matched10-update CFL2/20 cases from state1733 complete with zero inner misses, finite/sign endpoints at1743, matching base/numbered files and protected sources. Candidate47-48 versus control35 flow linear iterations stays below cap80; initial dt extrema ratios exactly10.
- Four focused tests pass and plot inspected. Candidate force changes and higher transient residual levels do not establish convergence or speedup. No production setting, coefficient, polar or physical label promoted.
- Next controlled continuous convergence study with retained late states and unchanged acceptance/guard; no concatenated-restart or lower-drag shortcut.

## 2026-11-18 - Register continuous matched CFL2/20 stationarity study

- Prepared301-update branches from identical protected state1733 with unchanged physics/targets, common50-update checkpoint policy and original three100-window acceptance. Pin both10-record pilot histories for exact replay.
- Three configuration/paired-guard tests pass. One thread per branch; concurrent time is not serial speedup. A failed peer stops its counterpart by declared operational policy. No CFD result or physical promotion at registration.

## 2026-11-18 - Preserve first acoustic-CFL study checkpoints

- Verified both51-update native/wall checkpoints at lineage1784, frozen finite histories, exact10-record pilot prefixes, zero recorded inner misses and protected source identities. Continuous301-update runs remain active.
- Checkpoint tool verifies earlier immutable checkpoints before creating each later package. No convergence or physical/polar release is implied.

## 2026-11-18 - Preserve first primary acoustic-CFL window endpoints

- Verified both101-update native/wall states at lineage1834 with frozen101-record histories, exact pilot prefixes and zero inner misses. Earlier51 checkpoints and original sources remain unchanged.
- Continuous301-update study remains active; no stationarity or physical qualification is implied by this checkpoint.

## 2026-11-18 - Preserve acoustic-CFL midpoint checkpoints

- Verified both151-update native/wall states at lineage1884 and froze151 records, with exact pilot prefixes, zero inner misses, unchanged earlier checkpoint identities and protected source files.
- Continuous301-update runs remain active. This midpoint backup does not establish stationarity or physical accuracy.


## 2026-11-18 - Acoustic CFL paired 201-update checkpoint

Verified immutable native/wall snapshots and frozen 201-record histories for both continuous CFL2/20 branches at lineage1934. All saved finite/sign checks pass, all inner-target misses are zero, both pilot prefixes reproduce exactly, earlier checkpoint hashes and protected source files remain unchanged. Runs continue toward the registered301-update limit; no convergence or physical release. Evidence: output/e387_acoustic_cfl_long/20261118/matched301/verified_000200.


## 2026-11-18 - Acoustic CFL paired 251-update checkpoint

Verified immutable native/wall snapshots and frozen 251-record histories for both continuous CFL2/20 branches at lineage1984. Finite/sign checks pass with zero inner-target misses and exact pilot prefixes. Protected sources and earlier verified checkpoint identities remain unchanged. CFL2 has completed its301-update budget; CFL20 remains active. No convergence or physical release. Evidence: output/e387_acoustic_cfl_long/20261118/matched301/verified_000250.


## 2026-11-18 - Completed continuous acoustic CFL convergence comparison

Both common-start CFL2/20 branches complete301 uninterrupted updates to lineage2034. All six native/wall checkpoint pairs per branch pass limited finite/sign checks, earlier immutable identities and protected sources remain unchanged, both pilot prefixes reproduce exactly, final base/numbered endpoints match and all inner-target misses are zero. Both FAIL the unchanged force/density/transition convergence screen: final100 CD spans2.997/15.725% against0.1%, worst density logRMS-9.073218/-8.834124 against-13 and transition-2.120068/-2.168470 against-6. No production setting, coefficients or optimization labels promoted. Five focused tests pass; both figures inspected. Full evidence and decision: output/e387_acoustic_cfl_long/20261118/matched301/REPORT.md. Updated plans/CURRENT_PROJECT_STATUS.md; all workers finished.


## 2026-11-18 - Reference initialization and exact native lineage audit

Verified four pinned reference input identities and four tagged solver/config source files without new CFD. Reference starts from freestream;100,000 is its maximum budget and20 is a startup regression index, not a convergence guarantee. Confirmed initialization/default differences and both selected2034-update native ancestries, correctly skipping input aliases from failed/cap20 attempts. All counted endpoints meet inner targets. No missing required preliminary solve, corrupted input chain or root cause found. Three focused tests pass. Preserved report/source excerpts/lineage evidence and defined a bounded three-update fresh/warm feasibility check with no physical release.


## 2026-11-18 - Bounded fresh/warm initialization feasibility

Both three-update cases at identical current CFL20 settings pass finite/sign native/wall, fixed-CFL, zero-inner-miss and base/numbered endpoint checks. Only RESTART_SOL differs between final configurations. Fresh flow linear iterations71-72 versus53 warm are below cap80. All protected source hashes and warm input identity remain unchanged. Different starts do not establish speedup or a cause; no coefficients or labels released. Five initialization-related tests pass. Evidence/report: output/e387_initialization_probe/20261118/fresh_warm3. Next is a separately registered continuous fresh-start convergence test with exact pilot replay, bounded budget and original acceptance.


## 2026-11-18 - Registered continuous freestream convergence test

Prepared301 continuous fresh updates at unchanged feasible CFL20/cap80 settings; no native input or offset. Only budget/output frequency change from fresh3 pilot. Exact pilot replay, retained50-update snapshots, original three100-window screen, existing guard and5400-second bound required. Two focused configuration/rejection tests pass. Warm301 is only an initialization-sensitivity comparison. No automatic extension or physical/label release.


## 2026-11-18 - Verified freestream51 checkpoint

Continuous fresh CFL20 run reaches the first immutable checkpoint at51 completed updates. Native/wall finite/sign checks pass, frozen history is consecutive and exactly replays the three-record pilot, all flow/SST/LM inner-target misses are zero and protected pilot/warm identities remain unchanged. Run remains active; no convergence or physical release. Evidence: output/e387_fresh_convergence/20261118/continuous301/verified_000050.


## 2026-11-18 - Verified freestream101 checkpoint

The continuous fresh run passes finite/sign and frozen-history checks at101 completed updates, with exact pilot3 replay, zero inner-target misses, unchanged earlier saved state and protected source identities. This is the first primary wall endpoint for later100-update comparisons; the run continues unchanged. No convergence/physical release.


## 2026-11-18 - Verified freestream151 midpoint

Midpoint native/wall snapshot and frozen151-record history pass finite/sign, consecutive-record, exact-pilot and zero-inner-miss checks. All earlier saved state hashes and protected source identities remain unchanged. Continuous freestream301 test remains active with original settings and gates; no convergence or physical release.


## 2026-11-18 - Verified freestream201 checkpoint

The continuous fresh run passes native/wall finite/sign and consecutive frozen201-record checks, with exact pilot replay, zero inner-target misses, preserved earlier states and protected source hashes. Primary endpoints101/201 now support a full100-update wall comparison. Run continues to registered301 limit; no convergence or physical release.


## 2026-11-18 - Verified freestream251 checkpoint

Saved native/wall state and frozen251-record prefix pass finite/sign, exact pilot, consecutive-history and zero-inner-miss checks. Earlier snapshot identities and all protected pilot/warm sources remain unchanged. The continuous run remains active toward301 updates; no convergence or physical release.


## 2026-11-18 - Completed continuous freestream convergence study

All301 uninterrupted fresh updates complete with exact pilot3 replay, zero inner-target misses, fixed CFL20, finite/sign saved states, final identities and preserved inputs. All six checkpoints and frozen histories verified. The original convergence screen FAILS: final100 CL/CD/CMz spans11.765/23.931/5.375% against0.1%, worst density/transition logRMS-8.964125/-2.053505 against-13/-6. Fresh startup does not resolve convergence within this budget; no setting, coefficients or labels promoted, no automatic extension. Four focused tests pass; full/late-window plots inspected. Evidence and decision: output/e387_fresh_convergence/20261118/continuous301/REPORT.md.


## 2026-11-18 - Registered matched ILU0 efficiency diagnostic

Prepared serial ten-update LU_SGS/ILU0 comparison from the same protected fresh301 state, with unchanged physics/flux/CFL20/FGMRES/tolerance1e-6/cap80. Three tagged source identities/excerpts archived. Predeclared finite/zero-miss, short-trajectory consistency and20% work/time benefit screens;300-second bounds and existing guard. Two configuration/decision tests pass. This tests computational economy, not a root cause or outer-convergence cure; no production or physical labels promoted.


## 2026-11-18 - Completed matched ILU0 efficiency diagnostic

Both serial ten-update common-start cases pass finite/sign, zero-inner-miss, fixed-CFL, base/numbered and registered short-trajectory consistency checks at lineage311. Largest force difference2.451e-7 and native relativeL2 difference2.335e-7. ILU wall time71.892s versusLU_SGS93.953s is23.481% lower in this single ordered pair, but flow iteration totals514 versus490 increase4.898%. The preregistered joint work/time screen FAILS and candidate status remainsfalse; no retrospective threshold changes or production/physical labels. Four focused tests pass, figure inspected, protected sources preserved. Report/evidence: output/e387_ilu_probe/20261118/matched10. Repeated order-balanced prospective timing is needed before claiming reliable cost benefit.


## 2026-11-19 - Registered prospective repeated ILU timing protocol

Prepared three serial common-start10-update pairs with alternating AB/BA/AB order, unchanged physics/CFL20/tolerance1e-6/cap80 and guard,300-second per-run bounds. Require finite/zero-miss, exact prior history replay and preserved consistency screens. New prospective cost criterion uses wall time directly: each paired ratio<1 and median<=0.8, with iteration counts descriptive. Prior joint-screen failure remains unchanged. Three policy tests pass. Partial order balance and small sample size are explicit; no production or physical labels promoted.


## 2026-11-19 - Verified first repeated timing pair

AB pair01 completes with both numerical-feasibility and short-trajectory consistency checks passing, exact prior histories and preserved protected inputs. LU_SGS67.14178s, ILU55.25427s; single-pair reduction17.705% is below the prospective20% materiality threshold, and aggregate decision remains pending. Four policy tests pass, including finite-positive timing rejection. No physical or production promotion.


## 2026-11-19 - Verified reverse-order timing pair

BA pair02 completes with both feasibility and consistency checks passing, exact prior history replay, preserved common starts and source hashes. ILU55.20163s thenLU_SGS66.50303s gives approximately17.0% lower ILU runtime. Final three-pair screen remains pending; no production or physical promotion.


## 2026-11-19 - Completed repeated ILU timing verification

All six common-start ten-update runs pass feasibility and exact prior history replay; all three pairs pass preserved consistency screens, with unchanged source/prior hashes. Partial counterbalance AB/BA/AB and serial nonoverlap verified. ILU reductions17.7051/16.9938/17.1668% give median paired17.1668%, below the prospective20% screen; no promotion or retrospective threshold change. Counts490 LU versus514 ILU are descriptive. Six tests pass; timing figure inspected. Complete evidence/report: output/e387_ilu_repeats/20261119/alternating3. Timing check is closed; outer convergence remains unresolved and no automatic extension or physical labels follow.


## 2026-11-19 - Registered CFL20/200 common-cap headroom check

Source-supported dt/implicit-diagonal mechanism motivates one bounded ten-update common-start comparison at fixed CFL20/200, common cap200 and unchanged1e-6 target/LU_SGS/physics/flux. CFL20 exact prior cap80 history replay and initial tenfold DT extrema scaling are additional gates; any inner miss blocks feasibility. Three tagged source identities/excerpts retained, resource estimate recorded and two configuration/rejection tests pass. Serial cases10 updates/600 seconds each with existing guard; no adaptive changes, automatic extension or physical/label release.


## 2026-11-19 - Completed CFL200 common-cap feasibility check

Both common-start ten-update cases pass finite/zero-inner-miss/fixed-CFL and native/wall identity checks at lineage311. Common cap200 CFL20 control exactly replays prior cap80 history; first Min/Max DT ratios are10 within1e-8 relative. Candidate flow linear work82-87 versus49 control leaves cap200 headroom. Larger transient evolution and higher residuals do not establish convergence/accuracy; no production or physical labels promoted. Four focused tests pass, both figures inspected, protected source identities unchanged. Complete report/evidence: output/e387_high_cfl_probe/20261119/matched10. Next is a separately budgeted continuous convergence test with original gates, not automatic extension.


## 2026-11-19 - Registered continuous CFL200 stationarity test

Prepared301 uninterrupted updates from original fresh301 input, fixed feasible CFL200/cap200/LU_SGS/tolerance1e-6 and unchanged physics/flux/mesh. Only budget/output frequency differ from pilot. Retained50-update native/wall checkpoints, exact pilot10 automatic integrity guard, existing inner/nonfinite guard and10800-second operational bound. Original three100-window force/density/transition screen unchanged. Two configuration/guard tests pass. No matched long-control speedup or physical/label release claimed; no automatic extension.


## 2026-11-19 - Continuous CFL200 pilot replay verified

First ten records of the active continuous study exactly replay the completed pilot; automatic replay/inner guard passes, copied native input matches the protected original fresh301 state and all source/pilot hashes remain unchanged. Frozen prefix/receipt saved in continuous301/verified_pilot10. This is prefix integrity only, not a saved new native endpoint, convergence or physical release.


## 2026-11-19 - Verified first two continuous CFL200 saved states

Native/wall and frozen-prefix checks pass at51/101 updates (lineages352/402), exact pilot10 replay and zero inner-target misses; protected sources and earlier saved identities remain unchanged. Fixed checkpoint discovery to distinguish history-only verified_pilot10 receipts from numeric native-state checkpoints; three configuration/guard/checkpoint tests pass. This verifier-only fix does not change the active solver/settings. Packages verified_000050/000100 retained; no convergence or physical release.


## 2026-11-19 - Verified continuous CFL200 midpoint

Native/wall checkpoint and frozen151-record history verified at lineage452, with finite/sign checks, exact pilot10 replay, zero inner-target misses and unchanged earlier saved/source identities. Solver remains active toward301 updates; no convergence/physical release. Package: continuous301/verified_000150.


## 2026-11-19 - Verified continuous CFL200 primary201 checkpoint

Finite/sign native/wall and frozen201-record checks pass at lineage502, with exact pilot10 replay, zero inner-target misses, earlier saved-state identities and protected source/pilot hashes preserved. Primary101/201 endpoints now permit the first100-update wall comparison. The continuous run remains active toward301; no convergence or physical release.


## 2026-11-19 - Verified continuous CFL200 checkpoint251

Native/wall checkpoint and frozen251-record history pass finite/sign, exact pilot replay, zero-inner-miss and preserved earlier/source identity checks at lineage552. Continuous run remains active toward301 updates; no convergence or physical release. Package: continuous301/verified_000250.


## 2026-11-19 - Completed continuous CFL200 stationarity study

All301 uninterrupted updates complete in4331.73s to lineage602 with exact pilot10 replay, zero inner-target misses, fixed CFL200, six finite/sign saved states, final file identities, frozen-prefix integrity and preserved source/pilot hashes. Original convergence screen FAILS: final100 CL/CD/CMz spans5.9653/22.1976/10.2222% against0.1%; worst density/LM1/LM2 logRMS-7.894740/-5.975837/-1.454196 against-13/-6/-6. Flow linear iterations68-87 remain below200. Six focused tests pass; all three figures inspected. No production setting, coefficients or labels promoted, no automatic extension. Report/evidence: output/e387_high_cfl_long/20261119/continuous301. Next is isolated endpoint residual localization before another recovery experiment.


## 2026-11-19 - Registered isolated lineage602 residual export

Prepared one diagnostic update from a copied CFL200 endpoint, unchanged settings exceptITER/output request, bounded300 seconds. Fixed region definitions and raw/per-area norm meanings; require own-history raw RMS reconciliation within1e-6 log units, exact native/source identities and zero inner misses before localization acceptance. Five pinned source excerpts record storage-stage limitations. Two configuration/independent norm tests pass. No source modification, convergence, physical error, root cause or polar release claimed.


## 2026-11-19 - Verify isolated CFL200 residual localization

- Completed one protected endpoint602 diagnostic update to603; all three exported raw RMS norms match the same probe history within8.50e-9 log units, below1e-6. All175775 nodes map uniquely; zero inner misses and source hashes unchanged.
- Raw squared residuals concentrate near the trailing edge for density and downstream for transition; post-export drilldown distinguishes the narrow corridor from off-axis downstream transport. Alternative area-normalized norms are diagnostic only.
- Retained compressed export/native input, reproducible analysis, three inspected figures and report. Four focused tests pass. Localization does not establish root cause, outer convergence or aerodynamic accuracy; no labels/settings promoted.


## 2026-11-19 - Audit trailing-edge and downstream scalar transport

- Read-only native/export neighborhood audit with pinned tagged source trace; source inputs preserved. LM fields stay inside implementation bounds; farfield ghost prescription is not boundary-node equality.
- Identified shared unbounded second-order SST/LM reconstruction as a testable hypothesis, not an established cause. Net residual terms and face states remain unobserved.
- Two audit tests and four prior extraction tests pass. Recorded a bounded paired scalar-limiter test as the next prospective experiment; no CFD or labels released in this audit.


## 2026-11-19 - Register paired scalar-limiter test

- Prepared common-native602 NONE/VENKATAKRISHNAN scalar-limiter comparison, ten updates each with600-second per-branch bounds and unchanged physics/flow/CFL200/linear targets. Scalar reconstruction change affects both SST and LM.
- Preregistered feasibility and final-three residual progress screens before CFD; two tests pass. No automatic extension or physical/production promotion. Preserve audit/probe bytes across checkouts.


## 2026-11-19 - Complete bounded scalar-limiter comparison

- Both common-native602 branches complete ten updates with zero inner misses, finite/sign endpoints, exact first control record replay, protected sources and exact base/numbered identities.
- Limited candidate FAILS the preregistered progress screen: final-three mean logRMS differences are approximately0 density,+0.5952 intermittency,+0.4654 transition-Re. Retain NONE; no automatic extension, production setting or labels promoted.
- Four focused configuration/progress/archive tests pass; six-panel figure inspected. Hardened verifier failure reporting without changing the registered solver settings, budget or criteria. Root cause and outer convergence remain unresolved.


## 2026-11-19 - Separate temporal scales and inspect hotspot mesh gradation

- Saved-history OLS alternation audit distinguishes ten-update zigzag from dominant hundred-update slow drift. Alternation predates restart; no physical frequency or node time series inferred.
- Geometry-only hotspot stencils identify edge-adjacent cell-area ratios up to11.5113 without an inversion/cause claim. Three analytic/geometry/provenance tests pass; temporal figure inspected.
- Proposed a bounded common-native602 CFL damping discriminator before any remesh or long continuation; no new CFD or labels released.


## 2026-11-19 - Register developed-state CFL damping discriminator

- After the requested one-minute interval, preregistered one ten-update CFL20 run against immutable verified cached CFL200 control, identical native602 and spatial operator. No control rerun or timing claim.
- Prospective amplitude, residual safeguard and density-progress screens; timeout600 seconds and unchanged feasibility targets. Two tests pass. No automatic long extension or physical/production release.


## 2026-11-19 - Complete developed-state CFL discriminator

- CFL20 ten-update branch passes integrity/inner-target checks against protected cached CFL200 control. Density mean logRMS improves0.342708; gamma worsens0.263477 and fails the safeguard. Registered amplitude screen fails; no setting promoted.
- Curved monotone density startup contaminates the linear-detrended alternating projection. Preserved original failed screen and added explicit post-run shape interpretation/analytic counterexample; drag still reverses every update.
- Five tests pass, figure inspected, inputs/endpoints preserved. Next output-only four-update wall-force replay before further tuning; convergence/cause remain unresolved.


## 2026-11-19 - Register output-only wall-force replay

- Four-update native602 CFL20 replay changes only budget/output cadence; require exact cached-prefix history, zero inner misses, finite/sign snapshots and unchanged source files.
- Pinned pressure/traction definitions; preregistered final pressure/total printed-coefficient agreement1e-6 before component interpretation. Two analytic/config tests pass; timeout300 seconds with no extension. No physical or production release.


## 2026-11-19 - Preserve missing-first-snapshot result and register coverage recovery

- Four-update wall replay exactly matches cached history; available states and force reconciliation pass, but missing index0 fails the original four-state coverage gate. Preserve that failure.
- Register separate five-update replay requiring four snapshots1-4, exact history prefix and original native/wall snapshots1-3 byte-identical. No physics/numerics change or threshold relaxation;300-second cap. Two analytic/config tests pass.


## 2026-11-19 - Verify recovered wall snapshots and localize drag changes

- Five-update output-only replay matches cached history; four consecutive finite/sign snapshots and original shared native/wall bytes verified. Original four-update coverage failure preserved. Zero inner misses, protected inputs and final identities pass.
- Pressure/printed force agreement within2.121e-7; total within3.658e-7. Pressure dominates alternating drag increments, and95.6-97.9% of absolute nodal pressure-force changes lie in final5% chord. Not a root cause or physical-error fraction.
- Four analytic/archive/conservation tests pass; figure inspected. No production, convergence or physical/optimizer release.


## 2026-11-19 - Register isolated fan-gradation geometry experiment

- Traced abrupt mesh-size jumps to coarse trailing-edge fan quads against thin body-layer quads. Original generator/mesh/mesher identities pinned; no cause or physical claim.
- Separate experiment/e387-fan-gradation branch exposes fan count with default7 unchanged. Register exact fan7 replay then single fan28 candidate with fixed geometry/settings and prospective boundary/topology/gradation/resource screens. No CFD or automatic sweep.
- Three analytic/boundary/parameter tests pass. All original CAD and accepted reference artifacts preserved.

## 2026-11-19 - Verify control mesh equivalence before fan28

- Preserved failed exact-byte replay. Verified all nodes, oriented cell connectivity and directed marker edges after remapping. Registered a separate geometric control criterion before generating the candidate.

## 2026-11-19 - Complete fan28 geometry comparison

- Boundaries match exactly and topology passes. Maximum area ratio 6.7939 exceeds the registered limits, and minimum corner quality falls to 0.10258. Candidate rejected for flow comparison. Archived both meshes and the same-scale figure.

## 2026-11-19 - Identify the remaining fan28 interface jumps

- Independent polygon-area and edge-parent inventory recovers the registered peak and shared-edge counts. Fan28 has zero quad-quad, nine mixed and two triangle-triangle edges above ratio four in the registered window.

## 2026-11-19 - Establish single-vertex feasibility and bound the patch trial

- Seven positive incident triangles, 14 checked edges, local peak 6.794 to 4 within roundoff. Remaining window peak 6.115. Three analytic tests pass. Registered the multi-vertex patch criteria before running it.

## 2026-11-19 - Verify geometry-screened E387 triangle patch

- Three free vertices, 37 affected edges, maximum ratio 3.9500. Reloaded geometry, full topology and all fixed geometry checks pass. Added serialization and corner tests. Registered a bounded common-freestream startup check.

## 2026-11-19 - Verify SU2 startup on the patched mesh

- Exact control configuration, three complete updates, zero flow/turbulence/transition target misses, validated finite endpoint at 176956 points. Registered the matched continuous 301-update comparison with original acceptance gates.

## 2026-11-19 - Complete matched continuous patched-mesh test

- E387 patched-mesh comparison completed 301/301 updates in 19.9 minutes. Numerical screen did not pass. Physical validation remains open.

## 2026-11-19 - Locate patched-mesh convergence failure downstream

- Two isolated single-update residual exports, exact source preservation, six RMS checks against their own histories, two focused tests. Revised density peak at x/c=6.822; downstream share 99.99997%. Hold DMS labels and preserve original mesh.

## 2026-11-19 - Close fan-gradation trial with common-interface feasibility check

- A cut along existing mesh edges cannot retain the complete revised window while preserving the original downstream hotspot neighborhood. Two synthetic connectivity tests pass. No new flow case or coefficient release.

## Fixed-exterior E387 mesh verified - 2026-11-19

Repositioned 36 vertices inside a closed 671-cell cavity. Verified the 251555 exterior cells and all connectivity on the serialized mesh. Peak area ratio fell from 11.5113 to 3.8500. Two geometry tests passed and the rebuilt archive matched byte for byte. See output/e387_fan_gradation/20261119/fixed_exterior.

## Fixed-exterior mesh startup passed - 2026-11-19

Three SU2 updates passed all inner targets and endpoint checks on the verified local patch. Registered the matching 301-update freestream test with identical original solver settings.

## Controlled fixed-exterior E387 flow comparison

Fixed-exterior E387 SU2 case completed 301/301 updates in 31.8 minutes. All run integrity checks passed: True. Steady numerical screen passed: False. Final 100-update spans for lift, drag and moment: 11.691%, 23.948%, 5.210%. See output/e387_fan_gradation/20261119/fixed_exterior/continuous301/REPORT.md. No aerodynamic coefficients released.

## Registered inner-tolerance sensitivity on the original mesh - 2026-11-20

The controlled trailing-edge edit did not bring forces close to stationarity. Use the original native301, mesh and matched ten-update control for a one-option test of linear tolerance 1e-6 versus 1e-8. Compare force differences against the control's observed ten-record drift. Two comparison tests pass.

## Original-mesh inner-tolerance comparison completed - 2026-11-20

Tightening the common linear tolerance from 1e-6 to 1e-8 had negligible impact over ten original-mesh updates from native301. Maximum paired lift and drag coefficient differences were 1.232e-7 and 1.992e-8; the moment difference was 9.459e-8. All controls, endpoint and target checks passed. Keep the original mesh and tolerance. The cause of the remaining nonlinear drift is unresolved; section coefficients remain unqualified.

## Slow E387 drag drift traced to wall shear - 2026-11-20

Across updates 201 to 301, integrated tangential skin friction accounts for about 94% of the signed drag decline on both the original and fixed-exterior meshes. Twelve archived wall snapshots and both endpoint force reports were checked. The previous trailing-edge pressure finding describes a shorter oscillation. See output/e387_fan_gradation/20261120/slow_drag_accounting/REPORT.md. Section coefficients remain unqualified.

## First-layer velocity tracks the early shear drift - 2026-11-20

Across ten original-mesh stations on both surfaces, the near-wall tangential speed and exported skin friction decrease at each saved state from update 201 to 251 to 301. Endpoint wall viscosity changes by less than 0.01% at each sample. The final 5% chord contributes 5.05% of absolute nodal shear drag change. Report and checked native/wall identities are in output/e387_fan_gradation/20261120/first_layer_drift. This accounts for early numerical evolution only.

## Later E387 drag budget confirms continuing shear drift - 2026-11-20

On the archived original-mesh CFL200 continuation, updates 502 to 602 give delta CD -0.00480277: wall shear -0.00486595, pressure +0.00006341 and remainder -0.00000023. Pressure reverses direction between the two 50-update halves; cancellation explains its small signed total. Verified six wall snapshots, endpoint and telescoping intervals. Coefficients remain unqualified. See output/e387_fan_gradation/20261120/developed_drag/REPORT.md.

## First-order flow reconstruction fails the short suppression test - 2026-11-20

One new ten-update SU2 case from native602 passed all six integrity checks but failed the preregistered combined drag-oscillation screen. Sign reversals fell from eight to two; the fitted peak-to-peak term grew during a large operator-switch transient. Printed pressure explains 99.84% of the paired endpoint drag difference. Retain second-order flow reconstruction. See output/e387_fan_gradation/20261120/flow_reconstruction/REPORT.md.

## Independent Fluent section benchmark readiness checked - 2026-11-20

The 2026 R1 Student installer is present, but the inspected ANSYS program tree contains no Fluent launcher. The v241 Fluent folder contains only two web assets. C: had 32.33 GB free; Ansys lists 50 GB for Student. Prepared the hash-checked original E387 mesh/configuration mapping, verified reference Reynolds number 199999.27 from printed dimensional quantities, and identified the matching NASA reference row. No Fluent run or cross-solver validation occurred. See output/e387_fan_gradation/20261120/fluent_readiness/REPORT.md.

## Fluent mesh exported from the verified E387 grid - 2026-11-20

The deterministic face-based export retains the original 175775 nodes, 252226 cells and two boundary markers. All 428001 serialized face records passed range and neighbor-count checks. Native Fluent import and independent cell reconstruction remain outstanding. See output/e387_fan_gradation/20261120/fluent_mesh/EXPORT.md.

## Independent Fluent-format mesh reconstruction verified - 2026-11-20

VTK 9.6.2 rebuilt every oriented cell of the E387 transfer mesh. The full-precision serialized coordinates and the exact membership of both boundary zones match the SU2 source. The readback uses float32 and preserves positive cell areas; see output/e387_fan_gradation/20261120/fluent_mesh/readback.json. Native Fluent import and flow validation remain pending.

## Native Fluent mesh-check journal prepared - 2026-11-20

The 2026 R1 journal imports the verified legacy mesh in 2D solver mode, requests mesh counts, zones and the native check, and records a transcript. Input identity and command sequence checked. No Fluent launcher was found in inspected locations. Native import and CFD remain blocked on a working installation. See output/e387_fan_gradation/20261120/fluent_mesh/EXPORT.md.

## Extracted Ansys Student media verified - 2026-11-20

All 459 extracted files matched the archive by length and CRC-32. Windows validated the publisher signature on setup.exe. The only mounted local disk has under 7 GB free against the published 50 GB Student requirement. Native Fluent import awaits a working installation. See output/e387_fan_gradation/20261120/fluent_readiness/EXTRACTED_MEDIA.md.

## Rotor-level DMS check against measured UNH-RVAT performance - 2026-11-20

- Branch experiment/rotor-evaluator-validation. Archived the UNH-RVAT Reynolds-dependence Cp-TSR data (CC BY 4.0, pinned commit, hashes). Ran the unchanged straight DMS with the existing NACA0021 full-angle polar at five tow speeds and three closures; nothing was fitted.
- DMS releases Cp at no more than 7 of 25 measured points per speed and none at 0.4 m/s. At the measured peak (TSR 1.9) it gives 0.07-0.10 against a measured 0.26-0.27, despite omitting strut losses. Streamtube refinement beyond 36 fails at an edge cell.
- Conclusion: the current DMS is not qualified for this solidity (Nc/R=0.84), and the helical design is about Nc/R~2. Do not rank actual designs with it. Next: test a dynamic-stall/vortex evaluator against the same data with a preregistered target. See output/rotor_validation/20261120/REPORT.md. All tests pass; CAD and E387 work unchanged.

## QBlade free-vortex wake reproduces measured UNH-RVAT peak (preregistered gate missed on run length) - 2026-11-20

- Added a scripted QBlade CE SIL route (aero/rvat_qblade.py) that writes self-contained VAWT .sim/.trb/.bld cases and runs each in its own process. The acceptance gates were preregistered and pushed (d9ba7c1) before any run.
- Primary LLFVW + OYE dynamic stall, blade-only: predicted peak at the measured TSR 1.9, Cp 0.301 vs measured 0.262. It passes the peak location, level, shape and 2.5-degree/16-revolution checks. It fails the preregistered periodicity gate at TSR 2.2 (-0.0115 > 0.01), so the preregistered verdict is FAIL.
- Labelled post-hoc amendment: 24-revolution reruns settle every point (max change 0.0019) and pass all gate values. With no dynamic stall the peak drops to 0.16; Gormont-Berg is unusable here.
- Not validation of the helical CAD rotor. See output/rotor_validation/20261120/qblade_llfvw/REPORT.md.

## QBlade free-vortex route passes preregistered lower-Re check at 0.6 m/s - 2026-11-20

- Preregistered (bef3305) before running: 24-revolution LLFVW + OYE, blade-only, NACA0021 polar, UNH-RVAT at 0.6 m/s (Re_c about 1.7e5).
- All six gate checks pass with no amendment: periodicity (max 0.0037), 2.5-degree step (0.279 to 0.277), peak TSR 1.9 vs measured 2.0, peak Cp 0.279 in [0.22, 0.38], curve shape, and a peak below the 1.0 m/s peak (0.308; measured fall 0.025, predicted 0.029).
- Same bias as at 1.0 m/s. Provisionally adequate for ranking straight high-solidity rotors over Re_c 1.7e5 to 2.8e5; not validation of the helical CAD rotor. See output/rotor_validation/20261120/qblade_llfvw_u0p6/REPORT.md.

## Helical CAD rotor fails preregistered QBlade feasibility test - 2026-11-20

- Built QBlade cases from the accepted doe1105base strip export (17 stations; quarter-chord radius, horizontal chord, LE-outward pitch 11.7-13.9 deg, 122.3 deg wrap). The QBlade twist sign was inferred from its AoA output on a straight rotor. Preregistered as e588ce9.
- With the NACA0021 surrogate polar and a provisional 6 m/s wind, two gates fail: TSR 3 window drift -0.154, and the 40-panel change at the peak is 0.021 > 0.02. Cp peaks at 0.134 at TSR 1.5 and is strongly negative above TSR 2; flipping the twist sign gives Cp down to -12.
- c/R about 0.8 is far outside the validated RVAT range (0.28). The route cannot rank helical designs yet. Next: check QBlade blade geometry against CAD, then an independent check at this chord/radius. See output/helical_qblade/20261120/REPORT.md.

## QBlade helical geometry placement verified - 2026-11-20

- Added a geometry probe (aero/qblade_geometry_probe.py) that recovers each QBlade panel radius and azimuth from induction-free kinematic outputs. It was developed on straight rotors, which also confirmed directly that positive QBlade twist puts the leading edge outward.
- Preregistered (6e7e921): QC-, LE- and TE-anchored helical inputs all place the quarter chord within 0.33 mm and 0.42 degrees of the CAD over the 122-degree wrap. Twist is about the tangent at the pitch axis. A phase-wrap (360-degree) analysis bug was disclosed and fixed with unchanged gates.
- The earlier helical feasibility failure is lifting-line model behaviour at c/R about 0.8, not geometry input. See output/helical_qblade/20261120/geometry_check/REPORT.md.

## Review fixes to the SU2 vs QBlade campaign; corrected QBlade summary - 2026-11-20

- Acted on an independent review. The SU2 decision now returns "inconclusive" whenever numerical gates fail; previously agreement alone could set QBlade usable. A case is complete only with exit code 0, done.json and every expected time step in order. Failures write failed.json, and the final restart is kept.
- Amendment B (preregistered before any target result): matched 40-inner-iteration case with gate N4 on mean Cp (<= 0.01) and torque against azimuth (RMS <= 10% of peak-to-peak). Amendment A: three SU2 cases on the actual wrapped mid-height CAD section.
- Correction: the QBlade straight-rotor result passes all preregistered gates at 0.6 m/s but failed periodicity at 1.0 m/s, passing only post-hoc, and covers a single rotor. The pushed tag qblade-straight-rotor-validation-v1 overstates this; plans/HANDOFF.md carries the corrected statement.

## Unwrapped-section polars built; preregistered polar gate P1 fails - 2026-11-20

- XFOIL on the conformally unwrapped mid-height section with the fixed recipe: tables at Re 3e4, 6e4 and 2e5 meet the coverage rule (-15 to +15 degrees, gaps <= 2 degrees). 1e5 (4-degree gap) and 3.6e5 (6-degree gap) do not, so P1 (needs 3.6e5) fails. Cl(0) of -0.26 to -0.33 at low Re on a near-symmetric foil suggests XFOIL low-Re artefacts.
- Information only, not qualifying: QBlade with the unwrapped polar (2-point off) gives 2D design Cp 0.251, 0.277 and 0.175 at TSR 1, 1.5 and 2 (periodic). The old NACA0021 + 12.8 degree representation gives 0.165 at TSR 1.5 and -0.222 at TSR 2. CD_max 1.5 changes Cp by <= 0.018. Comparison with SU2 on the real section is pending.

## XFOIL reliability check on NACA 0021 - 2026-11-20

- XFOIL with the fixed recipe has no symmetric-foil Cl(0) bias, but at Re 6e4 shows sweep-dependent solutions (0.28 lift asymmetry on a symmetric foil). At Re 2.7e5 it matches measured lift to 12.6 degrees, then misses the measured stall (holds Cl 1.1 to 20 degrees against a measured drop to 0.4) and under-predicts post-stall drag 2-4x.
- The XFOIL+Viterna polars therefore carry delayed stall into the 360-degree polar, likely the main polar error at TSR 1.5-2. Preregistered tests stay as specified; a hybrid XFOIL-attached plus measured-stall polar is the suggested next route. See output/profile_polars/20261120/xfoil_reliability/REPORT.md.

## Corrected 3D QBlade retest of the helical rotor - 2026-11-20

- Preregistered (61640e4): unwrapped placement, hybrid polars at three stations, 2-point off, 6 m/s. Now numerically stable (periodic; step and panel changes <= 0.0007), but F4 fails (circulation iterations reach the 100 cap at TSR 1.0 and 1.5).
- Cp is negative at every TSR (-0.27 to -3.06). A matched 2D check at the operating Reynolds number gives -0.74 with the hybrid polar and +0.13 with the XFOIL-only polar, so low-Reynolds stall data decide the sign. At 6 m/s the blades run at Re about 4e4-9e4: a potential design-level limitation, not established. See output/helical_qblade/20261121/REPORT.md.

## Wind-speed sensitivity of the corrected 3D helical model - 2026-11-20

- 4/6/8/10 m/s x TSR 1.0/1.5/2.0, both polar routes (information only). Hybrid: Cp -0.20 to -1.68 everywhere. XFOIL-only (optimistic): at most +0.05 at TSR 1.0-1.5. Wind speed shifts Cp by 0.04-0.25; the polar choice by 0.3-1.5.
- Very high solidity (sigma about 1.1) at low Reynolds number appears to be the dominant limitation; the peak may lie below TSR 1. Next: TSR 0.5/0.75, and a user decision on lower-solidity bounds. See output/helical_qblade/20261121/wind_sweep/REPORT.md.

## Lower-solidity what-if of the corrected 3D helical model - 2026-11-20

- Information study (SCOPE.md written before runs): same sections, radius scaled to c/R 0.50/0.35/0.25 (N=3) and 0.35 (N=2), TSR 1.5-3.0, 6 m/s, both polar routes, 32 runs, all periodic. No CAD, bounds or optimiser change.
- Lower solidity does not rescue the sections: XFOIL-only best about +0.05 (unchanged from the current design); hybrid negative everywhere (best -0.19). Cp still falls with TSR from 1.5, so drag at Re 5e4-1e5 dominates.
- Corrects the wind-sweep interpretation: low-Reynolds section aerodynamics, not solidity, is the main limit in this model. See output/helical_qblade/20261121/solidity_whatif/REPORT.md.

## Polar routes vs measured NACA 0018 at low Re - 2026-11-20

- Archived Rogowski et al. 2025 (CC BY 4.0, hashed); used only values stated in its text. Preregistered (da0e0df) before the run.
- No route is consistent: XFOIL-only, hybrid 0021 and hybrid 0015 all over-predict Clmax below Re 1e5 (about 0.9 vs measured 0.435 at Re 5e4). The hybrids match Clmax at 1e5-1.6e5 but stall 3-5 deg early.
- The measurement is from a tunnel with turbulence below 0.1%, likely a pessimistic bound for a rotor. Supports low operating Re as the main limit. See output/profile_polars/20261120/low_re_measured_check/REPORT.md.

## SU2 2D vs QBlade at c/R 0.8: inconclusive (numerics) - 2026-11-21

- All 11 preregistered cases completed. Verdict inconclusive: N1 periodicity (control TSR 2.0 -0.019, dphi1 +0.0106), N4 inner-iteration mean (40 vs 20 inner: -0.033) and AN1 (design TSR 1.5 -0.014) fail. Mesh and time step pass. No gate changed.
- For information: QBlade falls off faster with TSR than SU2; both pick TSR 1.0 on the target. The real wrapped section gives less 2D power than the pitched NACA 0021 (amendment-A prediction not supported), near zero by TSR 2.0 even at Re 3.6e5.
- Ordering-test R3 therefore fails; the ordering test can only return inconclusive unless amended. Plot fixed to show the inner40 check as a marker. See output/su2_rotor2d/20261120/REPORT.md.

## Size what-if of the corrected 3D helical model - 2026-11-21

- Information study (SCOPE written first): whole rotor scaled x2/x3/x4 at 6 m/s, TSR 1-2, both polar routes, 18 runs, all periodic. QBlade now selectable per OpenCL device; RTX 3060 matches the AMD iGPU to 1e-6.
- Size helps but not enough: XFOIL-only rises to Cp 0.16 (x4, TSR 1.5); hybrid improves but stays negative everywhere (best -0.18). At TSR 1-2 the blades are deep-stalled, so post-stall data dominate.
- Next information step: larger size combined with lower solidity (allows TSR 3+). See output/helical_qblade/20261121/size_whatif/REPORT.md.

## Assumption register and revised plan - 2026-11-21

- Graded every assumption by scientific backing (A-D) and impact; sourced or withdrew unsupported chat claims. See plans/ASSUMPTION_REGISTER.md.
- Key finding: measured small high-solidity rotors produce Cp about 0.16-0.3 at TSR 1.1-1.6 (Energies 11(6):1517; Tullis et al.), contradicting the hybrid-polar QBlade prediction of negative Cp. The what-if conclusions are now provisional.
- Next: qualify the evaluator against measured rotors closest to ours before any design-space decision or optimisation.

## Combined size and solidity what-if (provisional) - 2026-11-21

- 24 runs (chord and height x2, c/R 0.35/0.25, 2-3 blades, TSR 2-3.5), all periodic. Hybrid negative everywhere; XFOIL-only at most +0.07 at TSR 2; Cp falls with TSR.
- Confounded by strongly inclined blades (fixed wrap angle on a larger radius). Marked provisional: the running helical benchmark shows QBlade's TSR dependence is wrong for this rotor class. See output/helical_qblade/20261121/combined_whatif/REPORT.md.

## Helical-rotor benchmark: QBlade not qualified - 2026-11-21

- Preregistered (4a8d935). All three polar routes (XFOIL, hybrid, Sheldahl tables) fail against the measured 4-blade helical rotor (Nc/2R 0.95, chord Re 6.1e4; measured peak Cp 0.12 at TSR 1.8).
- Every route collapses above TSR about 1.5 (to -0.4 to -0.7 at TSR 2.3 vs measured +0.04), so the error is model-level in this regime, not polar choice. Below TSR 1.5 the Sheldahl-table route fits well.
- The hybrid route is not reliably pessimistic, so its negative Cp for our design is not evidence of no power. See output/rotor_validation/20261121/cheng_helical/REPORT.md.

## H-rotor benchmark and blind low-speed test - 2026-11-21

- Preregistered (b72cf72); amendment L committed blind (98e3ba0) before reading results. Hybrid route passes the straight H-rotor (RMS 0.029) but failed the helical rotor; Sheldahl tables fit the helical rotor below tip speed ratio 1.5 but fail here (RMS 0.098, amendment L fails).
- No airfoil data set reproduces both measured rotors with the same settings; the fall-off above about 1.5 also occurs with straight blades. QBlade is not qualified in any range. See output/rotor_validation/20261121/weber_hdarrieus/REPORT.md.

## One-day evaluator qualification: not qualified - 2026-11-21

- Preregistered (561f066; low-spin amendment c489b6e before reading). 12 QBlade configurations (dynamic stall x curvature correction x 3 polars) on both measured rotors, reformulated DMS (12 configurations), and a curved-blade consistency check.
- No fast evaluator passes on both rotors, in full or low-spin range, directly or with a linear correction. Configurations that fit one rotor miss the other by 0.06-0.3 in Cp. Reformulated DMS and curved-blade check also fail.
- Per the preregistration, the best fast model may only rank designs (labelled unvalidated) with validated CFD confirming winners. See output/rotor_validation/20261121/evaluator_day/REPORT.md.

## Finalist meshing fix (A20) - 2026-11-29

- PC A's N2_ripple failed twice ("bad object header version number"). Root cause: the smooth blade loft crosses itself near the blade ends, Fluent Meshing merged the blade voids into the rotor air and crashed while writing the mesh.
- The runner now rebuilds such a design with a ruled loft (A20), checks the mesh regions before writing, and reuses only meshes marked complete. Verified on the main PC: ruled N2_ripple meshes at 6 mm (502,587 cells) and the solver case prepares. No Fluent solve was run here.

