# Low-cost aerodynamic evaluator implementation plan

Status: active scope updated by user decision on 2026-11-15. Prioritize credible actual-section polars, DMS mean-power evaluation, a demonstrated 3D unsteady-wake route for helix/ripple, and selected CFD verification. AC is deferred and is not a required implementation or optimization gate. Some infrastructure below is already implemented; consult CURRENT_PROJECT_STATUS.md for evidence and outstanding qualification.

## Evaluator stack

| Evaluator | Purpose | Eligible output |
|---|---|---|
| Corrected double-multiple-streamtube (DMS/DMST) | Fast blade-element/momentum screening | Mean torque, power, Cp, operating trends; documented steady azimuthal-load diagnostics |
| Actuator cylinder (AC), deferred | Optional future independent mean-performance estimate | No current implementation, sampling budget or release dependency |
| 3D lifting-line/free-vortex-wake (LLFVW), initially through a proven QBlade route | Resolve the helical geometry and unsteady wake more directly | Time-dependent torque/forces, mean performance and assessed torque ripple |
| Fluent CFD and structural analysis | Later verification of selected candidates | Higher-cost flow/load and structural evidence, under their own validation gates |

DMS and AC are reduced-order aerodynamic models, not volumetric CFD. Do not implement AC as a renamed DMS calculation. Do not use ordinary HAWT axial BEM as the primary VAWT evaluator. Steady or quasi-steady azimuthal variations must not be promoted as validated unsteady torque-ripple labels.

## 1. Shared geometry contract comes first

Read the current six-parameter design and corrected G1 surface definition directly; do not triangulate or open SolidWorks for every operating point. Preserve the validated CAD as the source/reference check and use the same mathematical geometry for all evaluator inputs.

Create `aero/geometry.py` exporting a versioned aerodynamic station table:

- Actual section contours, normalized coordinates and shape hashes.
- An explicitly identified aerodynamic leading/trailing edge and chord; do not assume the CAD farthest-point chord definition automatically satisfies an airfoil solver's convention.
- Chord and pitch/orientation at each station.
- Aerodynamic reference/quarter-chord positions, their radii and azimuthal phases; the sharp-corner guide is not automatically the aerodynamic force line.
- Full 3D reference-line tangent, local frames and span/quadrature weights.
- Blade count, height, handedness, blade phases and declared reference radius/area.
- Arm/shaft geometry descriptors for separately identified parasitic-loss models.

Horizontal CAD sections are not automatically sections normal to a curved lifting line. DMS horizontal-strip and LLFVW lifting-line mappings require explicit projection/span-measure conventions. Do not multiply forces by a helical arc-length factor without verifying the associated section-plane/velocity transformation; that can double-count inclination.

Checks: station-to-CAD consistency, preserved original profiles, SI units, frame orthogonality and handedness, geometric quadrature convergence and reconstruction of default/C03/one four-blade geometry.

## 2. Actual section polars are the main prerequisite

Create `aero/polars.py` before a production DMS result. The recovered curved outlines must be assessed as aerodynamic sections; a nominal NACA profile is not a substitute.

The data contract is

\[
C_l=C_l(\alpha,Re,\text{section shape},\text{transition/roughness}),\quad
C_d=C_d(\alpha,Re,\text{section shape},\text{transition/roughness}).
\]

Derive the Reynolds-number coverage from the actual relative velocities, not only free-stream speed. Chord scaling affects Reynolds number; thickness and intermediate profile changes affect polar shape. Three baseline polar tables cannot automatically represent all intermediate sections and all thickness multipliers.

Implementation order:

1. Normalize and inspect representative contours at original and intermediate heights.
2. Demonstrate a supported polar-generation/import route, such as QBlade/XFOIL when applicable. Solver convergence, suitable contour topology, Reynolds/transition applicability and credible stall behavior must be checked.
3. Store converged polar points, failures, source, solver/version and assumptions. Never interpolate silently across failed runs.
4. Use documented broad-angle/360-degree extensions only where needed, retaining an extrapolation flag and sensitivity/uncertainty. Extrapolated static polars are not dynamic-stall validation.
5. Cache by shape hash, Reynolds grid, transition/roughness and method/version. Use section-shape interpolation/clustering only after demonstrating its error.

If this family is outside a polar tool's credible range, obtain suitable section data or escalate targeted section calculations rather than forcing that tool to produce numbers. A native CAD-valid profile is not automatically a validated aerodynamic polar.

## 3. Shared blade-element force kernel

Create `aero/blade_element.py` and `aero/metrics.py` before implementing competing induction models.

\[
\mathbf W=\mathbf U_\infty+\mathbf u_{ind}-\boldsymbol\Omega\times\mathbf r,
\qquad Re_c=\frac{\rho W_{section}c}{\mu}.
\]

The backend's documented section-frame projection determines W_section and the signed angle of attack. Do not reuse unverified straight-blade trigonometric formulas with arbitrary helical pitch offsets.

\[
L'=\tfrac12\rho W_{section}^2cC_l,\qquad
D'=\tfrac12\rho W_{section}^2cC_d.
\]

Transform forces into global coordinates, integrate with consistent span measures, and evaluate the actual shaft moment arm:

\[
Q=\sum_j\int[(\mathbf r-\mathbf r_0)\times d\mathbf F]\cdot\hat e_{rot}.
\]

Positive CAD phase goes from +X toward +Z. Thus for that motion convention, e_rot=(0,-1,0), Q=-M_y and Omega_vector=Omega*e_rot. Retain the signed moment and distinguish driving from resisting torque.

Shared outputs use frozen reference definitions:

\[
\Omega=\lambda_{TSR}U_\infty/R_{ref},\quad
\overline P=\Omega\overline Q,\quad
C_P=\frac{\overline P}{\tfrac12\rho A_{ref}U_\infty^3},\quad
C_Q=\frac{\overline Q}{\tfrac12\rho A_{ref}U_\infty^2R_{ref}}.
\]

Require Cp=lambda_TSR*Cq with matched definitions. Reference radius/area, physical motion policy and angle convention must be frozen before design comparisons; guide radius, enclosure guards and total shaft height must not be substituted implicitly for aerodynamic references.

Unit tests: zero coefficients produce zero force, known synthetic forces produce known signed torque, rotation/azimuth transformations agree with CAD, integration/refinement converges, and equal blade phase shifts are handled correctly.

## 4. Corrected DMS first

Create `aero/dms.py` using a documented VAWT formulation:

1. Discretize span/height and rotor azimuth/streamtubes according to the model's assumptions.
2. Solve upstream induction from blade-element loading and momentum balance.
3. Propagate the upstream wake state consistently into the downstream actuator.
4. Solve downstream induction; log residuals, iterations, relaxation and failures.
5. Integrate phase-averaged loads and mean performance across blades/stations.

Select and version the high-loading closure explicitly. Do not use classical formulas outside their valid induction range or hide nonconvergence by clipping all coefficients. Tip/end-loss, flow-curvature, finite-aspect-ratio and dynamic-stall additions are documented model options with separate tests, not assumed fixes.

Release first on a published straight-bladed benchmark and matched QBlade DMS cases, then on default/C03 and a four-blade control. A converged implementation is not yet validated for the entire recovered profile/helix family.

## 5. Actuator cylinder: deferred optional extension

Do not implement or schedule AC in the current scope. If later authorized because uncertainty or disagreement warrants it, create `aero/actuator_cylinder.py` with a separately implemented published AC loading/induction formulation. The following requirements apply only to that future extension: discretize loading around the actuator circumference, solve its coupled induced velocities and use the same geometry, polar and force contracts.

Record the exact AC variant, discretization, high-loading treatment and any spanwise-strip approximation. Verify its induced-flow operator and numerical convergence independently before comparing outputs against DMS/QBlade. Agreement is useful evidence; disagreement is a diagnostic, not proof that one model is correct. Do not average the two predictions automatically or fit weights without benchmark data.

## 6. Supported-model losses are an explicit tier

Begin with clearly labeled blade-only aerodynamics for model verification. Add arm/shaft effects through separately documented and checked coefficient/loss models or an unsteady backend that supports them. Retain both blade-only and corrected performance, and identify omitted physics.

The arm lengths, orientation and attachment positions depend on geometry. Their drag cannot be assumed constant across all designs. A constant omitted support term cannot support a sensitivity claim about R, twist or scale. Do not label a reduced-order blade-only result as full-supported-rotor performance.

## 7. Unsteady wake tier for ripple and helix sensitivity

Add `aero/qblade_adapter.py` only after proving the installed edition's VAWT geometry/polar import, helical lifting-line representation, execution and history-export route. Do not invent CLI flags or assume a batch API exists.

LLFVW also requires credible sectional polars and corrections; it is not experimental truth. Test wake/time/span resolution, startup discard and averaging windows before releasing torque RMS or peak-to-peak values.

The helical phase can cancel out of some independent-strip steady averages, making parameters such as twist distribution look insensitive. That is an applicability limitation, not evidence the parameter is physically irrelevant. Use the unsteady 3D tier to assess such effects before freezing inputs or claiming low-ripple optimization.

If the unsteady route is unavailable, keep the mean-performance tier usable and mark ripple as unavailable. Do not fill missing ripple labels with zero or an unvalidated DMS proxy.

## 8. Operating campaign and result contract

Earlier-plan nominal screening conditions, still to be frozen for this six-parameter geometry version:

- U = 4, 6, 8 m/s.
- lambda_TSR = 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4.
- rho = 1.225 kg/m^3; mu = 1.81e-5 Pa s, nominal air properties.
- 24 operating points per design per steady evaluator.

For ten accepted designs, the provisional initial steady sweep is **240 DMS operating evaluations**, plus benchmark/refinement work. No AC cases are scheduled. Runtime is measured in the pilot; prior illustrative seconds-per-run estimates are not guarantees. Start with a small operating subset before releasing the full grid.

Proposed unsteady promotion uses six points per selected design (three winds, TSR 1.5 and 2). Do not send all designs to expensive CFD. Expand a boundary-limited TSR sweep consistently if needed; do not cherry-pick per-design operating ranges.

Each result records geometry/polar hashes, model and correction versions, operating conditions, reference definitions, convergence/applicability flags, mean metrics, load diagnostics and warnings. Invalid metrics are null with explicit reasons. Cache identity includes all physics and numerical choices.

Only eligible benchmark/development data can calibrate or combine predictions. Keep later validation/final CFD separate from fitting, and split surrogate data by geometry rather than random operating rows of the same geometry.

## 9. Concrete implementation milestones

1. Aerodynamic station/frame extractor + polar schema/cache + unit/sign tests. Validate the actual section family and identify a usable polar backend.
2. Shared blade-element/metrics kernel and one benchmark polar/geometry fixture.
3. Corrected DMS pilot, convergence and matched-reference comparisons; default and C03 mean-performance curves.
4. Demonstrate the installed unsteady solver's helical-VAWT geometry/polar import, execution and torque-history export before promising automated wake evaluation. AC is deferred.
5. Demonstrated LLFVW route for unsteady histories, helix sensitivity and ripple.
6. Matched ten-design screening, uncertainty/applicability report and then optimizer integration. Full CFD remains a later verification tier.

The optimizer uses DMS for eligible mean-performance data. If torque ripple is an optimization objective, qualified unsteady results must enter the search or a documented second-stage search; checking finalists alone is verification, not ripple optimization. Remove the previous three-model fusion requirement. Use benchmark error, polar/correction sensitivity, unsteady comparisons and selected CFD evidence to assess uncertainty; do not invent AC predictions or disagreement labels.

Every successful project milestone gets checks, a changelog entry, commit and push. Do not alter accepted CAD or claim aerodynamic validation from geometric checks alone.

## Primary references

- [QBlade DMS/AC steady analysis overview](https://docs.qblade.org/src/user/bem/dms.html).
- [QBlade DMS theory](https://docs.qblade.org/src/theory/aerodynamics/dms/dmst.html).
- [DMS formulation for arbitrary rotor loading](https://wes.copernicus.org/articles/4/653/2019/index.html).
- [Comparison of VAWT aerodynamic models, including actuator cylinder](https://www.osti.gov/servlets/purl/1145801).
- [QBlade lifting-line free-vortex-wake theory](https://docs.qblade.org/src/theory/aerodynamics/lifting_line/lifting_line.html).
- [QBlade aerodynamic-model and geometry-correction choices](https://docs.qblade.org/src/user/turbine/aerodynamic.html).
