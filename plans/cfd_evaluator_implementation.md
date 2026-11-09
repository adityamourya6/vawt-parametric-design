# CFD evaluator implementation plan

Status: proposed implementation plan, not executed CFD or approved numerical accuracy. Current geometry checkpoint: `direct-g1-supported-rotors-v1`.

Sequence clarification: the [DMS/actuator-cylinder/unsteady-wake plan](low_cost_aerodynamic_evaluators.md) is the immediate next evaluator tier. This full-CFD plan is retained for later verification, after those lower-cost evaluators are established.

## 1. Scope

Build Python modules that prepare, execute, verify and score real CFD cases using an established solver. Do not write a new Navier–Stokes solver. Fast DMS/actuator-cylinder models, if added later, are a separate fidelity tier; they do not provide validated transient torque ripple for these helical rotors.

Use the current six geometry parameters and ten accepted supported models. The older implementation blueprint contains a superseded eight-variable geometry scheme; do not copy that scheme into the new evaluator. Its nominal operating conditions may seed a versioned pilot scenario, explicitly labeled provisional.

Start with default and C03. Include a four-blade case such as C02 before releasing the full ten-design campaign. C07 remains a geometry-envelope rejection.

## 2. Solver capability gate

Prefer Fluent automation because the earlier project blueprint names Fluent. Use a compatible, pinned PyFluent version or supported version-specific journals after demonstrating a working import/run/export route.

Observed environment: an ANSYS Student v241 directory exists, but the inspected Fluent directory contains a web subfolder and no solver executable was found. A usable solver, mesher, license, cell/core limits and automation support have not been established. PyFluent is absent. WSL was detected as a command but distribution listing failed; OpenFOAM availability is not established either.

First implementation: a capability report that records executable/version, successful batch launch, license/capacity, supported Python/API versions, available RAM/cores and meshing route. Keep CFD dependencies separate from the working CAD Python environment. If Fluent cannot run the mesh needed for convergence, choose a usable OpenFOAM/Linux or licensed compute backend; do not silently coarsen an inadequate mesh to satisfy a license limit.

## 3. Modules and contracts

| Module | Input | Output / required check |
|---|---|---|
| `cfd/schema.py` | Geometry ID, scenario, solver and numerical settings | Validated SI configuration; required physical/reference conventions |
| `cfd/geometry.py` | Fingerprinted accepted supported model | Dedicated CFD analysis copy, unified wetted boundary, component/face provenance and patch groups |
| `cfd/domain.py` | Geometry extents and domain policy | Stationary fluid region, rotating region, interface definitions and boundary labels |
| `cfd/mesh.py` | Fluid geometry, refinement/layer policy | Mesh, named zones, mesh-quality and wall-resolution reports |
| `cfd/backends/fluent.py` | Mesh and frozen case specification | Supported batch setup/run/restart, case/data files, transcripts and raw monitor histories |
| `cfd/monitors.py` | Solver histories | Per-revolution statistics, continuity/solver checks and averaging eligibility |
| `cfd/metrics.py` | Eligible force/torque histories and references | Mean torque/power, Cp/Cq, ripple, force components and load histories |
| `cfd/verify.py` | Pilot, refinement and benchmark results | Numerical credibility verdict, limitations and validation status |
| `cfd/registry.py` | All manifests and fingerprints | Immutable lineage, cache keys, explicit states and result/report index |

Conceptual entry point:

```python
evaluate_case(geometry_id, operating_point, numerical_policy, backend)
```

Return a structured result with `status`, `metrics`, `quality`, `artifacts` and `provenance`. Invalid or unconverged metrics are null, not zero power. Retain raw data for diagnostics even when a case is rejected.

## 4. Geometry-to-fluid preparation

1. Require accepted blade, rotor, support and coverage evidence with matching fingerprints.
2. Convert lengths from mm to m and verify extents/volume scaling.
3. Create a separate CFD copy. Fuse touching rotor solids or construct an equivalent single closed external wetted boundary. Remove internal contact faces and duplicate triangles, retaining component labels for force integration. Verify the union itself; pairwise CAD contact tests are not a fluid-mesh certificate.
4. Preserve blade, arm and shaft/hub wall groups. Do not import nine section sketches or internal construction curves as flow boundaries.
5. Resolve the shaft bore/bearing-region treatment explicitly. Keep a versioned simplification record; never modify the accepted native CAD or remove supports silently to obtain a mesh.
6. Test watertightness, manifoldness, normals, self-intersections, retained physical openings, region connectivity and tessellation error.
7. Preserve the active blade span H=0.410 m and full supported height 0.560 m as different quantities. The shaft extension must fit inside the fluid/rotating domains.

Initial motion assumption: all modeled blades, arms and shaft/hubs rotate rigidly together. No separate stationary bearing/stand has been defined. A different mechanical policy requires different wall groups and a versioned case definition.

## 5. Reference dimensions and sign conventions

Freeze the aerodynamic normalization before comparing designs. Do not use the allowed radius limit as the physical tip radius, and do not substitute guide radius R for the outside blade radius.

Proposed geometry-derived convention:

\[
r_{out}(Y)=\max_{\text{blade section at }Y}\sqrt{X^2+Z^2},\quad
R_{ref}=\max_{0\le Y\le H}r_{out}(Y),\quad
A_{ref}=2\int_0^H r_{out}(Y)\,dY.
\]

This is the active-blade rotational swept-envelope area. Also record `2*R_ref*H` as a diagnostic bounding-rectangle area. The convention is proposed; benchmark comparisons must use the benchmark's declared area/radius and explicitly report any conversion. Neither area includes the shaft extension as extra swept blade height. Compute dimensions with demonstrated sampling/quadrature convergence, excluding numerical enclosure guards from physical reference dimensions.

Use a separate symbol for tip-speed ratio:

\[
\lambda_{TSR}=\frac{\Omega R_{ref}}{U_\infty},\quad
\Omega=\frac{\lambda_{TSR}U_\infty}{R_{ref}},\quad
RPM=\frac{60\Omega}{2\pi}.
\]

The CAD positive phase increases atan2(Z,X). In right-handed XYZ coordinates this is rotation about **negative Y**:

\[
\hat e_{rot}=(0,-1,0),\quad \boldsymbol\Omega=\Omega\hat e_{rot},\quad
Q=\mathbf M\cdot\hat e_{rot}=-M_Y,\quad
P=\mathbf M\cdot\boldsymbol\Omega.
\]

Do not combine positive-Y Fluent moments with positive CAD phase without this conversion. Unit tests must confirm that a point on +X moves toward +Z, and that a tangential force producing that motion gives positive driving torque/power. Report fluid-on-solid forces and moments about a fixed point on the shaft axis. Initial azimuth is relative to the already-positioned CAD geometry; do not add the 75-degree top phase twice.

## 6. Pilot flow model and boundaries

Recommended starting model: three-dimensional, incompressible, transient URANS with a sliding rotating mesh, uniform inlet flow, pressure outlet and appropriate distant lateral/axial boundaries. Use a stationary outer region and an enclosing rotating region with nonconformal interface treatment. A steady MRF solution can initialize/debug, but must not be labeled a transient torque-ripple result. A 2D section run is a diagnostic, not validation of this helical rotor.

Use the full 360-degree rotor for directional cross-flow. Equal blade spacing does not justify a simple azimuthally periodic sector with the same fixed inlet wind.

Use SST k-omega as a candidate pilot closure, then assess its applicability using the actual Reynolds-number range and sensitivity to transition/inlet turbulence. Low-Re/transition behavior must not be assumed correct merely because a turbulence model runs.

For example, start a domain-size study around proposed clearances of 5 reference diameters upstream, 15 downstream and 5 to lateral/axial outer boundaries. These are initialization choices, not universal validated dimensions. The rotating interface must enclose every rotating component and its wall layers, with a tested margin and no solid crossings.

Earlier-blueprint nominal pilot inputs, still provisional:

- Wind speeds: 4, 6, 8 m/s.
- Air density: 1.225 kg/m^3; dynamic viscosity: 1.81e-5 Pa s.
- Uniform inflow, turbulence intensity 5%, length scale 0.1 times the declared reference diameter.
- Initial operating point: U=6 m/s, lambda_TSR=2.
- Expanded unsteady set: lambda_TSR=1.5 and 2 at each wind speed, six cases per geometry.

The first test must establish which sign of physical rotation is being commanded and how the rotating-wall velocity is interpreted relative to its moving cell zone. Separate this from any claim of self-starting behavior.

## 7. Meshing and time stepping

- Refine blade curvature, sharp guide corner, end tips, arm/blade junctions, near wake and rotating interface. A shared policy must give comparable resolution across designs.
- Use prism/inflation layers with a wall treatment and observed y+ distribution consistent with the turbulence model. For a wall-resolved SST pilot, target y+ around 1, then verify it from the solution rather than assuming a first-layer thickness is adequate.
- Reject invalid cells, disconnected fluid regions, missing patches/layers and unacceptable quality. Record cell count, quality extrema/distributions, layer coverage and interface quality. Freeze quantitative mesh-quality limits for the selected backend during the pilot.
- Define time step from angular increment and also constrain flow/interface Courant behavior:

\[
\Delta t=\frac{\Delta\chi_{rad}}{|\Omega|}.
\]

- Compare proposed angular steps of 2, 1 and 0.5 degrees; the final choice follows sensitivity evidence, not a fixed universal rule.
- Continue until cycle statistics and phase-resolved histories are repeatable within declared tolerances, then average complete revolutions. Use at least three consecutive candidate averaging cycles for the initial check; do not claim convergence after a predetermined revolution count alone.
- Save checkpoints and enforce runtime/resource ceilings. A ceiling hit is `insufficient_cycles` or another explicit status, not accepted convergence.

## 8. Raw outputs and metrics

Retain time, azimuth, pressure and viscous moment components, forces, solver residuals, mass balance, time step, Courant information and wall-resolution statistics. Split loads by blade/arm/shaft-hub groups and report their total.

\[
\mathbf M(t)=\int_{S_{rotor}}(\mathbf x-\mathbf x_0)\times\mathbf t_{fluid\to solid}\,dA,
\quad Q(t)=\mathbf M(t)\cdot\hat e_{rot}.
\]

\[
\overline Q=\frac1T\int_{t_0}^{t_0+T}Q(t)dt,\quad
\overline P=\Omega\overline Q\quad\text{for constant speed}.
\]

\[
C_P=\frac{\overline P}{\tfrac12\rho A_{ref}U_\infty^3},\quad
C_Q=\frac{\overline Q}{\tfrac12\rho A_{ref}U_\infty^2 R_{ref}},\quad
C_P=\lambda_{TSR}C_Q.
\]

\[
Q_{rms}=\sqrt{\frac1T\int[Q(t)-\overline Q]^2dt},\quad
Q_{pp}=Q_{max}-Q_{min}.
\]

Store dimensional ripple even when mean torque is zero/negative. Any normalized ripple requires a declared denominator and a near-zero guard. Use time-weighted integration if time steps vary. For variable speed use mean(Q(t)*Omega(t)), not the product of separate averages. Mechanical/generator/bearing losses are not inferred from CFD aerodynamic torque.

## 9. Verification and acceptance

Before fleet evaluation:

1. Deterministic unit tests for SI conversion, rotation/torque signs, moment origin, patch aggregation, averaging and Cp=lambda_TSR*Cq. Synthetic histories with known mean/RMS must be recovered.
2. Backend smoke test and a documented physical benchmark. A converged default result alone is not experimental validation.
3. At least three systematically refined meshes at a representative operating point, temporal refinement and domain/interface sensitivity. Check both mean power and torque ripple/phase shape.
4. Proposed initial refinement targets from the earlier blueprint: below 1% change in mean power and 3% in RMS ripple. Also declare absolute tolerances for near-zero outputs and compare estimated numerical uncertainty with the design improvements being sought. These are proposed pilot criteria, not achieved accuracy.
5. Per-case checks: finite histories, completed revolutions, solver/continuity behavior, observed mesh/wall quality, cycle-to-cycle repeatability and no unexplained sign or conservation failure.
6. Report numerical convergence separately from physics-model/experimental validation. Never label numerical repeatability alone as validated aerodynamic performance.

## 10. Implementation order and release scope

1. Capability probe, scenario/schema, reference conventions, registry and metric unit tests. No CFD campaign yet.
2. Default CFD analysis copy: unified wetted surface, wall groups, SI extents and domain/mesh report.
3. Default one-point transient pilot; retain its torque history and convergence assessment.
4. Numerical sensitivity/benchmark work, then the same operating point for C03 and a four-blade design such as C02.
5. Freeze evaluator/scenario versions and run one matched operating point on all ten accepted designs. Reuse eligible pilot cases through exact cache keys.
6. Expand to six operating points per design if runtime and credibility gates permit: **60 unique operating cases** for ten geometries, plus numerical-refinement and benchmark runs. A later broad TSR sweep is separate from this initial release.

Cache identity must include geometry/analysis-copy hashes, patch/motion policy, scenario, reference definitions, mesh, solver/version, turbulence/transition treatment, time-step/control policy and evaluator version. Resume attempts preserve history; successful exit is not an aerodynamic acceptance flag.

Each completed implementation step receives checks, a changelog entry, commit and push. No source CAD or geometric baseline is modified by CFD preparation.

## Primary references

- [PyFluent supported launch/version controls](https://fluent.docs.pyansys.com/version/stable/api/execution/launcher/launcher.html).
- [Fluent moving-reference-frame and sliding-mesh distinction](https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/flu_ug/flu_ug_sec_move_overview.html).
- [Fluent report definitions and raw monitor exports](https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/flu_ug/flu_ug_reporting_sec_monitoring_solution.html).
- [Official PyFluent torque-monitor example](https://github.com/ansys/pyfluent/blob/main/examples/00-fluent/mixing_tank_workflow.py).
- [OpenFOAM rotating-mesh tutorial, alternate backend reference](https://doc.openfoam.com/2212/examples/tutorials/incompressible/pimpleFoam/ami-rotating-fan/).

Solver syntax and supported APIs must be checked against the actual installed version during implementation; these references are not proof of local capability.
