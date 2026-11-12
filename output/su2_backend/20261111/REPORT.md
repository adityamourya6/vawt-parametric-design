# Working SU2 batch backend and custom-section mesh import

Installed the official SU2 8.6.0 Windows OpenMP package outside the project at
`C:/Users/adity/AppData/Local/vawt-tools/SU2-8.6.0`. No Fluent executable was
found in the inspected ANSYS Student installation. The installed SU2 launcher
reports its version and runs with two OpenMP threads without an MPI install.
No Windows security settings or system PATH were changed.

## Verified workflow

1. Downloaded the supplied incompressible NACA0012 hydrofoil case/config and
   mesh from the official SU2 and TestCases v8.6.0 repositories.
2. Ran the original case, then enabled aerodynamic CSV history output without
   changing its physics/numerical controls. It exits successfully after 54
   history rows; the final pressure log10 RMS is -10.06197. Final diagnostic
   Cl=0.53200442, Cd=0.008465969. This is an **inviscid hydrofoil in a bounded
   channel**, not a low-Re viscous airfoil validation case.
3. Converted the archived actual-section Gmsh mesh to SU2 format, preserving
   airfoil/farfield boundaries.
4. Ran a five-iteration incompressible Navier-Stokes, laminar, alpha=0,
   Re=100,000 custom-section import test. It exits successfully and exports
   finite Cl, Cd and moment history. **Five iterations are not convergence**;
   the diagnostic coefficients are not usable polar values and metrics remain
   null. The first attempt failed because only one moment-origin coordinate
   was specified; the corrected config includes X/Y/Z and both logs are kept.

`aero/su2_backend.py` now provides new-directory batch execution, timeout/exit
evidence, executable identity, release-banner checks and finite force-history
ingestion. Completion requires successful exit, the pinned version banner
and aerodynamic output. It never promotes a completed batch into physical
validation or actual-design metrics.

## Remaining numerical qualification

The official serial regression script lists iteration-20 pressure/velocity
residuals, Cl and Cd. Our two-thread Windows run does not reproduce that exact
four-number reference at the same history index. Expected and observed values
and absolute differences are retained in manifest.json. Do not call this a
passed exact regression or hide it by selecting another iteration. Platform,
thread and harness differences have not yet been isolated.

Thus the verified milestone is **batch mesh import / execution / force export**.
The numerical benchmark gate remains false. The custom case still needs an
applicable known-airfoil viscous/transition benchmark, mesh and wall-resolution
checks, time-step/domain studies and statistically converged forces. A fully
turbulent or laminar setting alone does not qualify actual low-Re transition.

## Reproduction and provenance

The manifest pins release URLs, binary/archive hashes and downloaded reference
input hashes. Original reference.cfg and official serial_regression.py are
retained with licensing. The force-export run's case.cfg changes only history
output. `custom_import/import_smoke_fixed.cfg` and section.su2 are inputs for
the corrected custom test.

```
from aero.su2_backend import run
run(PATH_TO_SU2_CFD, CONFIG_PATH, MESH_PATH, NEW_OUTPUT_DIRECTORY)
```

Destinations must be new. Version-specific use follows the
[official release](https://github.com/su2code/SU2/releases/tag/v8.6.0) and
[incompressible setup guide](https://su2code.github.io/docs_v7/Setup-Guide-Incompressible/).
Solver logs and histories are retained; temporary restart/visualization files
are excluded from this checkpoint. No solver binaries are vendored.

All 124 project tests pass. CAD, rotation policy and actual-design eligibility
are unchanged. Next isolate the reference regression discrepancy, then run an
applicable low-Re section benchmark before extending actual-section runs.
