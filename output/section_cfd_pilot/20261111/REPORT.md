# Approved rotation and section-CFD pilot preparation

User-approved motion policy: rounded-leading-edge-first operation, opposite
positive CAD phase. `aero/operating_policy.json` records motion_sign=-1 and
angular axis +Y. CAD positive phase and the signed force convention remain
unchanged. Accordingly, angular speed and shaft torque about -Y can both be
negative while their product, extracted power, is positive.

The baseline coverage was recomputed for this sign. The 4/6/8 m/s and TSR
0.5 through 4 operating grid remains provisional; the rotation approval does
not approve physical wind, TSR, turbulence or transition inputs. Full signed
histories and ranges are in baseline_coverage.json. These are sampled
uninduced kinematics, not guaranteed induced-flow bounds.

## Concrete pilot inputs

- Unchanged baseline midspan section (station 8), exact shape identity and
  source hash in pilot.json; normalized contour in section.dat.
- Re=100,000 at incidence -20, 0, 10, 20, 30, 40 and 50 degrees. The 20-50
  range addresses the failed XFOIL feasibility points; this single-Re pilot
  cannot supply a complete rotor polar family.
- Solver-neutral dimensionless cases: chord=1, speed=1, density=1,
  viscosity=1/Re. They are similarity inputs, not physical air properties.
- Explicit force projections matching the shared kernel: velocity is
  [cos(alpha),sin(alpha)], drag is parallel and positive lift is perpendicular
  [-sin(alpha),cos(alpha)]. No lift/drag/moment values have been generated.
- Gmsh geometry seed with a 20-chord-radius outer boundary, named airfoil /
  farfield / fluid groups and candidate near-wall layers.

## Mesh evidence

Gmsh 4.15.2 generated 31,384 nodes and 46,678 surface elements (triangles and
quadrilaterals). Minimum scaled Jacobian is 0.22445; independent polygon-area
checks also find positive orientation for every archived surface element.

The contour is a polygon through the exported section samples. Geometry
tessellation sensitivity, near-wall layer quality, solved y+, solver import,
mesh independence and force convergence remain unverified. A positive mesh
Jacobian is not a CFD mesh-acceptance certificate. The candidate first layer
of 5e-5 chord is a meshing input, not evidence of y+ <= 1.

Gmsh was installed outside the CAD Python environment in the user's local
vawt-tools directory. Its wheel's native DLL was restored next to gmsh.py
after pip --target failed to place it on the module's library search path.
No binaries are committed; the native DLL hash is recorded in capabilities.json.

## Backend and flow-model status

No usable local CFD backend was established. OpenFOAM/SU2/docker were absent
from PATH, WSL distribution listing failed, and no Fluent executable was found
under the installed ANSYS Student directory. PyFluent is absent. This is an
inventory of inspected routes, not proof that no solver exists elsewhere.
No solver-specific case or solution is claimed.

Candidate physics are unsteady laminar and a transition-capable URANS route,
subject to a verified backend/version. The [SU2 incompressible guide](https://su2code.github.io/docs_v7/Setup-Guide-Incompressible/)
and [transition guide](https://su2code.github.io/docs_v7/Setup-Guide-Transition/)
illustrate a possible future backend, not the selected or executed solver.
Low-Re section behavior must not be qualified solely by fully turbulent SST
convergence. Static 2D section coefficients also do not establish rotor
dynamic-stall or 3D accuracy.

## Verification plan and reproduction

The pilot specifies three mesh scales, three convective time steps and two
far-field radii. Check mass balance, residuals, wall resolution and statistically
stable force histories; test mesh, time-step, domain and transition assumptions.
First demonstrate the backend on an independent known-airfoil benchmark.
Acceptance tolerances need to be fixed with that benchmark before promoting
custom-section coefficients. No Cp, Cl, Cd or Cm acceptance is claimed here.

```
python -m aero.section_cfd_pilot NEW_OUTPUT_DIRECTORY
python -m aero.mesh_section_pilot NEW_OUTPUT_DIRECTORY PATH_TO_EXTERNAL_GMSH_PACKAGE
python -m unittest discover -s tests -q
```

Both preparation and mesh generation preserve existing evidence. Gmsh API
usage follows its [official manual](https://gmsh.info/doc/texinfo/gmsh.html).
All 122 project tests pass. Actual aerodynamic eligibility remains false.
Next establish a supported CFD backend and prove the batch import/run/export
route before launching the section force campaign. Accepted CAD is unchanged.
