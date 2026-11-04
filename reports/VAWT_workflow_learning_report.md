# Understanding the VAWT design workflow

Learning report | 2 November 2026

This report explains how our current CAD becomes a family of designs, how simulations produce a dataset, and how Bayesian optimisation uses that dataset to choose new evaluations. It distinguishes completed extraction work from proposed algorithms and unresolved implementation decisions.

Read the chapters in order the first time. Each stage answers four questions: what enters, what happens, what comes out, and what evidence permits the next stage. The workflow is a research plan, not a claim that an aerodynamic optimum has already been found.

Current scope: a helical vertical-axis rotor within a fixed height and maximum radial working space. Five continuous variables and one discrete blade count define the proposed search. The final CFD budget is ten operating cases across five geometries.

## 1. The complete process and its three main systems

The geometry system turns a parameter vector into a rotor. The model-evaluation system turns that rotor and an operating condition into performance measurements. The optimisation system learns from those measurements and proposes another parameter vector. Final CFD checks selected outcomes against the original baseline.

FLOW: Reference CAD -> extracted equations -> parametric generator -> geometry acceptance -> aerodynamic evaluators -> dataset -> surrogate models -> acquisition search -> new parameters -> repeat. At stopping, feasible Pareto candidates -> four finalists -> baseline-matched CFD -> supported recommendation.

The optimiser does not edit faces in SolidWorks directly. It supplies numbers to the generator. It also does not determine aerodynamic truth: it learns the labels that the evaluators provide. A wrong evaluator can therefore produce a confidently wrong recommendation.

The loop contains nested iterations. CAD rebuilds create geometry. Induction iterations solve aerodynamic flow estimates. GP fitting estimates surrogate hyperparameters. Acquisition optimisation searches for promising inputs. Outer Bayesian iterations add genuinely new evaluated designs. These are different operations and their iteration counts should be recorded separately.

Input: preserved reference CAD, design rules and a declared operating scenario. Output: traceable candidate geometries, evaluated records, a Pareto set and selected-condition CFD comparisons. Acceptance: each result must be traceable to a geometry version, solver configuration and quality check.

## 2. What we have completed, and what remains

Completed extraction work includes the three source profiles, native spline coefficients, profile placement, a construction helix and three loft connector chains. The baseline has top, middle and bottom sections at 410, 205 and 0 mm. Each section contains two circular arcs and a joining cubic spline. Equal nominal dimensions do not make these sections identical; their recovered curves differ.

The frozen blade side surfaces have a mathematical B-spline representation. A previous finite set of comparisons against exported CAD surface samples produced errors near floating-point precision, approximately 1.7e-13 mm. This is a sampled representation check, not a physical tolerance, a new-loft validation or an aerodynamic result.

Native rotor inspection found ten final solids and no reported body faults. It also found three small blade-to-lower-arm intersections, each about 3.3 cubic millimetres. Those contacts require an explicit treatment for the chosen downstream representation; they must not be silently called weld allowances or duplicate shafts.

Parametric modelling is still ongoing. A fresh native three-profile guided loft has not yet been accepted against the reference. Independent parameter changes, section-thickness deformation, support regeneration and full-envelope checks also remain to validate.

No aerodynamic optimisation result has been established. Material grade, structural acceptance limits, numerical parameter bounds, section polar coverage, evaluator calibration and the exact scenario weighting remain decisions to close before production sampling. This report explains how those decisions fit into implementation.

## 3. The six proposed variables and the fixed quantities

The design vector is x = [R_g, Phi, a, s_c, eta, N], where eta means t/c. R_g is guide radius; Phi is total angular wrap; a redistributes that wrap; s_c scales section chord; eta controls section thickness relative to chord; N is blade count, currently proposed as 2, 3 or 4.

Height H0 stays at 410 mm. The allowed outer working-space radius R_max stays fixed. The actual swept radius R_swept is calculated from the entire resulting blade surface. The constraint is R_swept <= R_max, not R_g <= R_max alone. R_g is about 127.5 mm in the extracted baseline; the measured baseline swept radius is approximately 137.95 mm.

An enlarged section can project farther outward without moving its guide anchor. Moving the guide inward can recover clearance. This coupling is why guide radius and chord cannot be sampled independently without feasibility checks. If every design must reach exactly the same swept radius, guide radius should instead be derived and the independent dimension drops by one. Our present plan uses a fixed maximum envelope.

The top, middle and bottom section locations, guide pitch for the baseline helix, blade angular spacing and regenerated arm endpoints are dependent quantities. Avoid presenting them as additional independent variables.

Pitch offset beta, taper and a separate radial-bulge control are possible extensions, not part of the current six-variable specification. Material and construction assumptions must be fixed and recorded. Section thickness eta is a shape property; hollow-wall thickness would be a separate structural input.

## 4. Recovering section and surface equations from CAD

For an arc in a section's own plane, q(alpha) = o + r[cos(alpha), sin(alpha)]. Here o is its centre, r its radius and the interval of alpha selects the actual arc. The baseline nominal arc radii are 170 and 100 mm. Centres, arc limits and junction points must also be preserved; the two radius values alone do not define the teardrop.

The joining spline is C_i(u) = sum_j B_j,3(u) P_i,j. The index i identifies a source section; P denotes recovered control points; B denotes cubic B-spline basis functions and u moves along the curve. A knot vector controls how those basis functions act. Control points generally do not lie on the curve. These are recovered coefficients, rather than points guessed from a screenshot. [1]

The existing side surfaces can be evaluated by S(u,v) = sum_j sum_k B_j,3(u) B_k,3(v) P_j,k for the extracted unit-weight patches. The general rational NURBS form also includes weights and a denominator. This finished-surface representation provides our comparison reference. It does not specify how a CAD kernel must recreate the same surface from three profiles.

Input: native sketch geometry and exact CAD exports. Output: numerical definitions, local frames and source fingerprints. Check curve endpoints, tangent continuity, plane positions and agreement with exported geometry. Preserve both source profiles and finished surfaces; they answer different questions.

RK4 is not needed to evaluate these algebraic curve and surface expressions. Numerical integration may later be used to integrate loads or evolve time-dependent states; it is not a method for discovering a spline from CAD.

## 5. Total twist, distribution and guide placement

Use s = y/H0, with s running from zero at the bottom to one at the top. Choose a consistent global Y-axis for the generator. Some explanatory figures use z for height; that notation must be mapped explicitly rather than mixed in implementation.

The proposed guide is theta(s) = theta_bottom + Phi[s + a*s*(1-s)]. Its world position is g(s) = [R_g*cos(theta), H0*s, R_g*sin(theta)]. All angles passed to trigonometric functions are in radians. The baseline magnitude Phi0 = 123 degrees corresponds to 123*pi/180 radians. Absolute CAD start-angle callouts depend on their reference plane, so use the verified world anchor convention.

Phi controls the angular difference between endpoints. The coefficient a changes the intermediate angle, while the endpoint values remain unchanged. With Phi = 120 degrees, the middle angle relative to the bottom is 60 degrees when a = 0, and 72 degrees when a = 0.4. Positive a accumulates more wrap in the lower half for positive Phi.

The derivative is dtheta/ds = Phi[1 + a(1-2s)]. Restrict |a| < 1 to keep progression in the same direction. This family mainly moves twisting toward one half; it cannot independently concentrate the maximum twist rate at the middle. That would require a further shape basis, not arbitrary spline-point changes.

For a = 0, the guide has constant pitch P = 2*pi*H0/|Phi|, giving 1200 mm per revolution at baseline. For nonzero a, local pitch varies. Pitch offset beta instead rotates the teardrop orientation about its anchor; beta is currently fixed.

## 6. From section parameters to a fresh CAD rotor

First express each recovered section relative to its guide anchor, using a local chord axis xi and thickness axis zeta. Apply xi_new = s_c*xi and zeta_new = s_c*k_t,i*zeta. One proposed definition is k_t,i = eta/eta0,i, making eta a common target thickness ratio for all three sections.

That common-target definition needs a baseline check: the source sections are not identical. If their measured eta0,i differ, one common eta cannot reproduce all three original sections exactly. An alternative is a thickness multiplier k_t applied to each original section, preserving baseline differences. The project must choose one convention before fitting polars or sampling designs. Current slides call eta a thickness ratio; the deformation mapping is still a proposed implementation, not a verified feature.

Place a section with p_i(u) = g(s_i) + Q_i*[xi_new, 0, zeta_new]^T at s_i = 0, 0.5 and 1. Q_i is a rotation matrix defining orientation. A rule for how Q_i follows a changed guide must be encoded; copying three original matrices blindly may give unintended incidence. Keep the recovered baseline as the reference and test guide-relative orientation explicitly.

Loft the three closed profiles along the guide with recovered connector correspondence: guide corner, large-arc/spline junction and small-arc/spline junction. Then rotate blade copies by 2*pi*k/N for k = 0,...,N-1. Recalculate both arm stations against the changed blade and hub surfaces.

Nonuniform section scaling changes circular arcs into elliptical curves. Exact baseline reconstruction can retain native arcs; general deformation needs supported transformed curves and fresh closure/tangency checks. Do not assume the original circle-radius dimensions remain valid after thickness changes.

## 7. Geometry validation and acceptance gates

The first gate validates parameter types, units, finite values and bounds. The next gate checks closed sections, nonintersecting outlines, sensible thickness and consistent point correspondence. Then verify guide anchors, valid loft construction, body count and native solid validity. A watertight triangle mesh alone does not certify native CAD validity.

Compute R_swept = max_surface sqrt(X^2 + Z^2) and enforce R_swept <= R_max. A coarse vertex sample can miss an extremum. Use progressively refined sampling or native extrema/closest-distance operations with an error tolerance. Record the tolerance and method, not only a pass flag. Check blade-to-blade separation over the complete height and support clearances.

At baseline inputs, compare new geometry with the frozen CAD reference: section positions, anchor locations, surface distances, volume and contact geometry. When surface parameterisations differ, identical (u,v) samples are not necessarily corresponding physical points. Use geometric nearest-surface comparisons or native distance checks, with sampling limits disclosed.

For a perturbation check, change one variable slightly in each direction, rebuild, and verify the intended change and all dependent relationships. Afterwards test combinations near the bounds. A successful baseline build cannot establish reliability throughout the design space.

Output: an accepted geometry record or a typed failure such as open_profile, loft_failed, envelope_violation or blade_collision. Keep rejection records. For CFD, choose a consistent rotor-body union or interface representation and resolve the known small overlaps. Structural contacts, rotating clearance and bearing adequacy are separate questions.

## 8. Section aerodynamics: the input that makes evaluation possible

The low-cost aerodynamic models need sectional lift and drag coefficients, not just a CAD solid. A polar describes C_L and C_D as functions of angle of attack, Reynolds number and the assumptions used to generate the data. For each changed section family, export normalised coordinates and identify the covered Reynolds-number and angle ranges.

Re = W*c/nu, where W is local relative speed, c is local chord and nu is kinematic viscosity. Changing chord, thickness or operating speed changes which polar data are required. The teardrop should not automatically inherit a familiar commercial airfoil's data. A matching thickness value does not establish matching aerodynamic behaviour.

Our proposed polar pipeline is: verify section coordinates -> choose a 2D section solver or trusted reference data -> generate a Reynolds/angle grid -> inspect convergence -> handle missing regions through an explicitly documented method -> validate against suitable evidence. Selection of that solver and any high-angle extrapolation remains open. More detailed section CFD may be required where simplified tools are unreliable.

Input to a rotor evaluator includes polars, spanwise chord and orientation, guide geometry, blade count, fluid properties and operating condition. Output includes performance and convergence metadata. If dynamic stall or other corrections are used, record their model identities and parameters. Those corrections introduce assumptions rather than removing the need for validation.

Changing thickness can therefore increase preprocessing cost even when the rotor evaluator is fast. Cache polar families by section geometry, Reynolds grid and solver version. Treat missing or unsupported polar coverage as a failed-quality condition, not as zero lift or zero rotor output.

## 9. DMS and actuator cylinder: fast mean-performance evaluation

DMS divides the rotor into streamtubes and treats upwind and downwind passages separately. Blade-element forces are matched to momentum changes, iterating induction estimates until the balance converges. Section loads are then integrated into rotor performance. Our use is fast mean-power and mean-torque screening, with quality flags for nonconvergence or unsupported conditions. [2]

The second evaluator is the specific mean-induction actuator-cylinder implementation, not every possible actuator-cylinder formulation. QBlade describes a cylindrical actuator with a global mean induction estimate, applied uniformly in this implementation. It produces a second mean-performance estimate under different flow assumptions. [3]

Shared inputs: accepted rotor geometry, section polars, wind speed U, rotational speed omega or tip-speed ratio lambda, density and viscosity. Record which blade-geometry features, inclination and helix effects each implementation actually accepts. A pilot must demonstrate compatibility with this rotor; it cannot be inferred from the availability of a VAWT solver.

Shared outputs for our dataset: mean torque, mean power or performance coefficients, solver status, iteration counts, runtime and settings hash. Do not treat loads from a steady model as validated unsteady torque-ripple labels. Keep the DMS and AC estimates in separate columns.

The QBlade rotor DMS/AC module has a dimensionless normalised mode, so an automation adapter must verify its output convention before dimensionalising results. Use the actual rotor geometry and declared reference area consistently. Similar estimates indicate agreement between models; they do not prove accuracy. [4]

## 10. Unsteady wake evaluation and torque histories

The proposed LLFVW evaluator represents blades through lifting lines, calculates sectional loads using polar data, and explicitly evolves the shed wake. It is a time-dependent aerodynamic model, unlike the mean-performance labels used for initial fast screening. Its intended contribution is a torque history Q(t), from which we calculate mean torque and fluctuation. It still depends on section data and modelling choices. [5]

For our workflow, feed it the same accepted geometry, fluid properties and operating condition used by the comparison models. Save a time or azimuth array, total rotor torque and, where available, per-blade torque. The total rotor signal matters: phase cancellation between multiple blades can reduce net fluctuations even if individual blade loads remain variable.

Discard a declared startup interval. Compare averages and RMS values over complete late revolutions. Repeat with a longer duration or finer temporal resolution on pilot cases until the changes in these outputs meet declared tolerances. Use consistent time weighting, especially when output times are not equally spaced.

Output quality includes convergence across revolutions, sampling resolution, wake settings, duration, missing samples and runtime. Do not calculate RMS directly from a startup-dominated signal. A forced-speed case measures torque at a prescribed rotation rate; it does not demonstrate self-starting or generator-coupled acceleration.

RK4 could be one numerical integrator inside a dynamic simulation, depending on its implementation. It is not a replacement for the aerodynamic model and does not decide how accurate its physical assumptions are. We will use the evaluator's documented numerical scheme and benchmark the resulting loads.

## 11. Turning solver output into the objectives

At a steady prescribed speed, mean power is P_bar = omega*Q_bar. For samples Q_j over an accepted late-time interval, Q_bar = mean(Q_j), and Q_RMS = sqrt(mean((Q_j-Q_bar)^2)). RMS measures fluctuation about the mean, rather than total torque magnitude. If omega varies, average omega(t)*Q(t), rather than multiplying two separately averaged signals.

The optimisation targets are to maximise scenario energy E and minimise a declared aggregate torque fluctuation J_Q. Define E = sum_k Delta_t_k*P_bar(x,U_k,lambda_k). Durations in hours produce watt-hours when power is in watts. The proposed three-hour scenario still needs approved durations and an operating policy. Equal one-hour durations at 4, 6 and 8 m/s would be one explicit example, not an established wind distribution or annual-energy estimate.

The deck proposes J_Q as mean Q_RMS over three winds and two TSRs, namely 1.5 and 2, giving six cases. Record those choices and any weights. Absolute RMS in N m permits a small-output design to look smooth; the low-ripple finalist therefore needs at least baseline scenario energy. Normalised ripple can be reported separately but should not replace the objective silently.

C_P,ref = P_bar/(0.5*rho*A_ref*U^3), using fixed A_ref = 2*R_max*H0, compares output relative to the allowed footprint. Conventional C_P uses the design's actual swept area and should be stored separately. For matched comparisons, omega = lambda*U/R_swept(x). A larger guide radius does not directly substitute for R_swept.

Electrical efficiency, generator losses and bearing friction are absent unless explicitly modelled. Aerodynamic energy is not delivered electrical energy.

## 12. Data records and reproducibility

Use separate linked records instead of a single spreadsheet row that hides multiple simulations. A design record stores design_id, parent/version, six inputs, derived dimensions, geometry hash and geometry status. A case record stores design_id, evaluator_id, U, lambda, omega, polar_id, solver settings, completion status and runtime. A metric record stores its case_id, mean quantities, RMS, accepted time window and units.

Time histories belong in separate arrays or files with case identifiers. A dataset row for an energy objective must point to all contributing case records and the scenario-definition version. Preserve raw model outputs even when a later calibration changes the objective label.

Illustrative record, not a simulation result: design_id D0017; R_g_mm 125; Phi_deg 120; a 0.2; chord_scale 1.05; thickness_ratio pending convention; N 3; geometry_status envelope_checked. Case D0017_U6_L2_WAKE could then contain torque_history_path, Q_bar_Nm, Q_RMS_Nm and status. Until evaluated, numerical performance fields stay missing rather than invented.

Convert geometry units explicitly: CAD may use millimetres, while solver loads require consistent SI units. Log random seeds and package versions. Cache only when geometry, polars, conditions and evaluator settings match. Duplicate parameter vectors do not necessarily produce duplicate cases if settings differ.

Use development training and validation designs to tune models. The sixty sealed designs must remain isolated until the final independent assessment; do not use them for sensitivity decisions, calibration, acquisition settings or repeated model selection. Version every accepted milestone, with code, definitions and validation evidence. This session cannot write to .git, so local artifacts are not automatically verified remote backups.

## 13. Sampling designs and counting evaluations correctly

A design is one geometric parameter vector. A case is that design at one operating condition with one evaluator. The proposed budget has 480 initial designs, at most 180 Bayesian additions and 60 sealed test designs: up to 720 unique designs if duplicates and failures are replaced. These counts do not mean 720 CFD runs.

Of the 480 initial designs, 252 are allocated to Morris trajectories. With five continuous inputs, each trajectory uses six points. Fourteen trajectories per blade count and three counts yield 14*6*3 = 252. The remaining 228 designs provide space-filling coverage. Latin hypercube sampling is one candidate: it stratifies each continuous marginal before mapping the unit cube into physical bounds. [6]

For illustration, three winds times eight TSRs would give the deck's 24 steady conditions per design. The exact TSR grid is not yet fixed. Three winds times two ripple TSRs give six unsteady cases. Do not switch between an optimised TSR and a common TSR when comparing candidates without declaring a control-policy change.

The full steady budget is 720*24*2 = 34,560 model-cases across DMS and AC. At an assumed five seconds per model-case, that is 48 serial hours. Polar preprocessing, CAD failures, retries, data handling and benchmark studies are additional costs. Time assumptions must be replaced by pilot measurements.

Random rejection of infeasible points can distort coverage. In particular, removing single Morris points breaks the paired trajectory. Construct a feasible parameter domain or replace complete invalid trajectories, and retain the original sampling plan and rejection log.

## 14. Morris screening and dimensionality reduction

For an objective f and normalised input x_i, an elementary effect is EE_i = [f(x + Delta*e_i)-f(x)]/Delta. A Morris trajectory changes one coordinate at a time, while many trajectories explore different regions. SALib produces signed mean mu, mean absolute effect mu_star and spread sigma; mu_star indicates influence, while large spread can reflect nonlinearity or interactions. It does not identify a particular interaction by itself. [7,8]

Our decision rule is to compare rankings across blade counts, operating conditions and objectives. Only consider fixing a variable when its effect is weak and stable, its uncertainty is acceptable and local follow-up checks support that conclusion. Retain a variable that is weak for energy but important for torque fluctuation or feasibility.

All points in a trajectory must use the same objective definition and evaluator protocol. Missing ripple labels mean that a complete ripple sensitivity calculation is unavailable for that trajectory. Do not fill those labels with steady-model ripple or with the surrogate's own predictions and call them measured sensitivity.

This is variable screening: the reduced space keeps interpretable original parameters. PCA instead constructs combinations of correlated columns. PCA of input coordinates alone does not determine which parameters affect performance, so it is not our default reduction method.

Ranges matter. A parameter can look unimportant inside a narrow range and influential over a wider range. Final numerical bounds are therefore part of the scientific problem definition, not arbitrary software settings. When a variable is fixed, save the selected value and reason, rebuild the domain and reassess feasibility. The sealed test set cannot supply evidence for that choice.

## 15. Combining evaluators without hiding disagreement

Keep separate DMS, AC and wake outputs first. To combine two mean-performance estimates, use paired development cases with an appropriate reference and examine bias, error versus operating condition and ranking consistency. The ten final CFD cases should remain a final comparison if used that way; using them to tune fusion changes their role to calibration data.

A proposed simple calibration fits y_ref = b0 + b1*y_model on development pairs, with validation on separate pairs. A proposed weighted estimate is y_hat = sum_m w_m*y_m_corrected, with weights summing to one. Inverse-variance weighting w_m proportional to 1/v_m is justified only under suitable error assumptions, including treatment of bias and correlation.

DMS and AC share geometry and polar data, so their errors may be correlated. With a defensible error covariance matrix C, a general linear weighting uses w = C^(-1)*1 / [1^T*C^(-1)*1]. In practice, sparse or ill-conditioned calibration data can make such weights unstable. This equation describes an option, not an implemented or validated fusion scheme.

Calling this a Kalman filter would be premature. A Kalman filter has a state, prediction/update equations and a measurement model. Our current task is combining static performance estimates. Learn calibration and uncertainty from evidence, or retain separate estimates when evidence is insufficient.

Most importantly, mean-power models cannot create an unsteady torque-RMS label. Fit the energy and ripple objectives from appropriate evidence. Record model disagreement as a diagnostic and potential reason for further evaluation, not automatically as an error bar guaranteed to contain reality.

## 16. Gaussian processes: learning a response surface

The surrogate learns how evaluated parameter vectors relate to an objective. Write y = f(x) + epsilon. A Gaussian process specifies a prior mean m(x) and covariance k(x,x'), allowing predictions to depend on similarity to observed designs. For each objective, it returns a predictive mean and variance; a kernel and its fitted length scales control that similarity. A GP implementation and kernel choice still need to be selected and validated for this project. [9]

For a simple Gaussian observation model, define K_y = K(X,X) + Sigma. Then mu(x*) = m(x*) + k_*^T*K_y^(-1)*(y-m(X)), and latent variance v(x*) = k(x*,x*) - k_*^T*K_y^(-1)*k_*. Implementations solve linear systems rather than explicitly forming an inverse. Observation uncertainty and latent uncertainty must be distinguished.

Our proposed setup normalises continuous inputs using the declared bounds and standardises objective values using training statistics. Fit separate energy and ripple models if their evaluated design sets differ. Do not replace missing objective observations by zeros. If an acquisition implementation requires a common baseline, supply a compatible multi-output model and complete appropriate objective records.

Blade count takes three allowed values. One practical proposal is to compare acquisition candidates separately at each count while using a suitable count-aware surrogate; avoid treating a fractional blade number as buildable. Sparse data at one count should be visible in its validation results.

Validate predictions with held-out development data using MAE/RMSE, baseline-relative errors, ranking and uncertainty-coverage diagnostics. High predictive variance may encourage exploration. Low variance does not establish physical accuracy or correct polar data. Hyperparameter fitting is an inner numerical task, not another physical evaluation.

## 17. Pareto optimisation and qLogNEHVI

There are two objectives: more energy and less fluctuation. Design A dominates B when it is at least as good in both and strictly better in one. Nondominated evaluated designs form an observed Pareto set. There may be several useful compromises rather than one universal best rotor.

For a maximisation interface, use F(x) = [E(x), -J_Q(x)] with a consistent transform. Hypervolume measures the region dominated by the Pareto set relative to a fixed, suitably worse reference point. Its value depends on objective scaling and that reference point; keep both fixed when monitoring improvement.

BoTorch's qLogNEHVI is the proposed batch acquisition function for noisy multiobjective improvement. It uses the surrogate distribution to estimate the benefit of a batch, including uncertainty in existing outcomes; its logarithmic formulation supports numerical stability. It does not simply pick the largest predicted energy or the largest variance. [10]

The inner acquisition search explores candidate parameter combinations, enforcing simple bounds and any available constraint model. A separate CAD gate checks the actual built geometry. Compare allowed blade counts, remove duplicates and pending evaluations, and propose up to twelve new distinct feasible designs. BoTorch provides mixed/discrete acquisition optimisation tools; the final implementation must match the chosen model and API. [11]

For every proposal, run the declared evaluators, store real labels and quality flags, then refit. Predicted improvement becomes evidence only after evaluation. Invalid geometry is a feasibility outcome; solver failure is a quality outcome, not automatically a poor objective value. Maintain typed failure records and consider an explicit feasibility model when failures are frequent.

## 18. The budget conflict and two coherent resolutions

The deck currently allocates 312 designs to unsteady wake evaluation, or 312*6 = 1,872 cases. At an assumed five minutes per case, this is 156 serial hours. But a complete two-objective Morris screen needs all 252 initial Morris designs, all Bayesian additions need the declared objective evidence, and sealed ripple tests need their own labels.

Option A preserves 312: allocate 72 initial development designs, 180 Bayesian additions and 60 sealed tests to the unsteady evaluator. This supports an initial ripple surrogate and ripple-labelled BO additions, but not a full 252-design Morris analysis of ripple. Energy-only screening cannot justify dropping a parameter for the joint objective. Add targeted ripple checks or retain uncertain parameters. The 72 initial designs should be selected for coverage, not merely high energy.

Option B provides complete ripple labels for the Morris set: 252 initial + 180 additions + 60 sealed = 492 unsteady designs, assuming those sets are distinct. That is 2,952 cases and about 246 serial hours at five minutes each. The 228 other initial designs can remain mean-performance-only. This supports the stronger two-objective screening claim but increases the unsteady budget.

These are proposed resolutions, not a silent change to the presentation budget. Select one after pilot timing and evaluator verification. If fewer than 180 additions are used, costs decrease. Count rejected geometries, retries and benchmark cases separately.

There is also no guarantee that 480 initial or 720 total designs suffice. Diagnose learning curves, prediction quality, feasibility and model disagreement. A larger number of inaccurate or poorly distributed labels may be less useful than fewer validated, informative evaluations. Preserve the ten-case final CFD allocation unless the study scope is explicitly revised.

## 19. One complete Bayesian cycle and when to stop

Start with accepted development observations. Compute objective labels from the declared scenario, fit calibration only on authorised development pairs, then fit the GP models. Check validation and diagnose unusual residuals before acquisition search. Store a model checkpoint with training design IDs and preprocessing statistics.

Propose a batch of up to twelve new parameter vectors. Generate each CAD, apply geometry gates, replace failed proposals under a documented rule, and dispatch the required aerodynamic cases. Cache compatible existing results. If jobs run concurrently, mark pending designs so they are not proposed again. Resume interrupted jobs from their recorded state.

After completion, accept only quality-controlled objective labels, update the observed Pareto set and calculate hypervolume in the fixed transformed objective space. Record how many proposed, accepted, failed and newly evaluated designs the batch actually contained. Refit for the next batch. Fifteen batches of twelve give a maximum of 180 additions, not fifteen total geometries.

The proposed progress trigger is less than one percent relative hypervolume gain for three consecutive batches, together with acceptable development validation and stable evaluator quality. Handle zero or tiny starting hypervolume carefully. A plateau can mean an inadequate model, overly tight bounds or excessive failures; diagnose those before concluding that further search is unhelpful.

Stop at the budget limit or a justified progress decision. Freeze the model and decisions before opening the sealed set. Report independent test performance once. If results cause redesign or retuning, those tests have become development data and a new independent assessment is needed. No stopping criterion here proves a global optimum.

## 20. Finalists, ten CFD cases and the final recommendation

Choose four distinct feasible finalists from evaluated candidates: energy leader; low-ripple candidate with at least baseline scenario energy; a balanced compromise; and an alternative stable under declared development sensitivity checks. Specify the compromise and robustness rules before selecting. If one design occupies several roles, select another justified distinct candidate rather than pretending it is several geometries.

Compare baseline plus four finalists at U = 4 and 8 m/s, with lambda = 2. That is five geometries times two conditions, giving ten transient CFD cases. For each geometry, set omega from its actual swept radius. Use consistent fluid conditions, reporting definitions and accepted averaging windows. The report does not prescribe a complete mesh setup; numerical credibility still requires convergence evidence.

CFD outputs are Q(t), mean torque, mean power, torque RMS and flow diagnostics. Calculate power gain G_P = 100*(P_design-P_baseline)/P_baseline only when the denominator is meaningful. Report signed absolute differences when the baseline is near zero. Compare both mean and fluctuation; a higher peak instantaneous torque is not evidence of higher mean energy.

The two CFD conditions do not directly validate the entire three-wind energy scenario or all six ripple conditions. They provide selected-condition evidence and model-discrepancy checks. CFD remains a numerical model, not experimental proof.

The final package should include geometry and parameter files, versions, per-case quality evidence, baseline comparisons, trade-offs and limitations. A suitable conclusion is that a design improved specified simulated metrics within the explored domain. Do not claim delivered electrical energy, self-starting, fatigue life or commercial readiness without their respective evidence.

## 21. Implementation order, software roles and open decisions

Step 1: accept the fresh baseline loft and its geometric comparison. Existing project tools include reproduce_blade.py, profile_placement.py and tools/prepare_native_loft.py; their presence does not imply the native reconstruction milestone is complete. Preserve the reference CAD and frozen coefficients.

Step 2: close parameter semantics, especially thickness-ratio mapping and guide-relative section orientation; choose numerical bounds through feasible perturbations. Step 3: regenerate supports and accept complete rotor geometry across representative parameter combinations. Step 4: obtain section polar coverage and verify that chosen aerodynamic tools can represent the helical geometry and be run reproducibly.

Step 5: benchmark baseline operating cases and pilot runtimes. Step 6: fix scenario durations, TSR grid, averaging windows and quality thresholds. Step 7: resolve the unsteady budget, generate the sampling plan and seal the independent test set. Step 8: evaluate the initial development designs and perform justified sensitivity screening. Step 9: implement and validate GP fitting and batch acquisition. Step 10: run the loop, freeze decisions, assess tests, select finalists and run the ten CFD cases.

Software roles: SolidWorks builds and checks native geometry; Python/NumPy/SciPy handle geometry calculations and data processing; SALib supplies Morris sampling/analysis; an aerodynamic solver supplies DMS, AC and wake cases after compatibility checks; BoTorch/GPyTorch are proposed for GP-based optimisation; ANSYS Fluent supplies final CFD comparisons. Automated adapters and licence capabilities must be demonstrated, not assumed.

This report is a learning and implementation blueprint. It does not create those solver integrations. No production dataset, accepted parameter bounds, calibrated fusion scheme or optimised rotor is being claimed by generating the document.

## 22. Algorithm map and questions to check your understanding

CAD extraction takes native curves and returns coefficients and relationships. B-spline evaluation maps curve parameters to coordinates. The generator maps design inputs to geometry. CAD checks map geometry to acceptance or typed failures. These stages establish shape, not performance.

DMS and mean AC take geometry, polars and conditions and return mean-performance estimates. LLFVW returns unsteady loads and torque histories. Metric processing converts quality-controlled cases into objectives. Calibration, if validated, corrects or combines comparable mean labels while retaining raw outputs.

Morris uses planned input perturbations and measured outputs to rank influence. A GP predicts objectives and uncertainty from evaluated designs. qLogNEHVI scores possible new batches. Acquisition optimisation searches those scores to propose inputs. None of these replaces the aerodynamic evaluation of new candidates.

CFD evaluates a small selected comparison set. Pareto selection expresses the trade-off between energy and fluctuation. A final recommendation combines feasibility, evaluated outcomes and validation scope.

Self-check: Can you explain why R_g is not R_swept? Why the source section spline differs from a twist-distribution coefficient? Why a = 0 is a constant-pitch helix? Why missing ripple values cannot be replaced by zero? Why ten CFD cases do not validate every operating condition? Why an optimiser's proposal is not a measured result? Why a well-fitting surrogate may still learn biased physics? If you can answer these questions and follow one design through its linked records, you understand the central workflow.

## 23. Worked example: follow one candidate through the system

Every number in this example is hypothetical and is not a measured result for our rotor. Suppose a candidate has R_g = 125 mm, Phi = 120 degrees, a = 0.2, chord scale 1.05, a valid thickness setting and three blades. The generator keeps H0 = 410 mm and produces a blade with a calculated swept radius of 135 mm. It may proceed only if that radius and the rest of the geometry satisfy the declared limits.

At U = 6 m/s and lambda = 2, prescribed angular speed is omega = 2*6/0.135 = 88.89 rad/s, approximately 849 rpm. Suppose an accepted late-time torque history gives Q_bar = 0.020 N m and Q_RMS = 0.004 N m. Mean aerodynamic power is then 88.89*0.020 = 1.78 W. A one-hour contribution at this condition is 1.78 Wh. Other scenario conditions must be evaluated separately before calculating total scenario energy.

DMS and AC supply their own mean estimates for this same case, while the wake calculation supplies the recorded fluctuation. The case record links each value to its evaluator, geometry and averaging window. If the wake calculation fails, ripple remains missing. The energy calculation does not create that missing torque history.

After the required cases finish, the candidate's objective record enters development training. The GP may predict that a slightly different guide coefficient improves the trade-off, and the acquisition search may select it for the next batch. That prediction is not accepted as performance until the new geometry and aerodynamic evaluations have run.

If selected as a finalist, this candidate later receives the two planned CFD cases. If CFD disagrees with the lower-cost ranking, report the disagreement and reconsider the recommendation. Never substitute the hypothetical values above into the project dataset.

## 24. References and project evidence

[1] SciPy, BSpline: https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.BSpline.html

[2] QBlade, Double Multiple Streamtube Method: https://docs.qblade.org/src/theory/aerodynamics/dms/dmst.html

[3] QBlade, Mean Induction Actuator Cylinder Method: https://docs.qblade.org/src/theory/aerodynamics/dms/mean_ac.html

[4] QBlade, DMS/AC Analysis Overview: https://docs.qblade.org/src/user/bem/dms.html

[5] QBlade, Lifting Line Free Vortex Wake: https://docs.qblade.org/src/theory/aerodynamics/lifting_line/lifting_line.html

[6] SciPy, LatinHypercube: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.LatinHypercube.html

[7] SALib, Morris sampling: https://salib.readthedocs.io/en/latest/api/SALib.sample.morris.html

[8] SALib, Morris analysis source and documentation: https://salib.readthedocs.io/en/stable/_modules/SALib/analyze/morris.html

[9] BoTorch, GP model interfaces (final kernel/model selection remains open): https://botorch.readthedocs.io/en/stable/models.html. GPyTorch regression tutorial: https://docs.gpytorch.ai/en/stable/examples/01_Exact_GPs/Simple_GP_Regression.html

[10] BoTorch, acquisition functions including qLogNEHVI: https://botorch.readthedocs.io/en/stable/acquisition.html

[11] BoTorch, mixed and continuous acquisition optimisation: https://botorch.readthedocs.io/en/stable/optim.html

Project evidence: reports/helical_baseline/ANOMALY_RECHECK.md; output/mathematical_blade/blade_equations.json; reports/helical_baseline/source_sketches/native_construction_details.json; frozen blade_nurbs_baseline.json; and the current presentation and Q&A preparation. Documentation was consulted on 2 November 2026. Counts, thresholds, allocations and proposed equations in this report are project choices rather than source recommendations.
