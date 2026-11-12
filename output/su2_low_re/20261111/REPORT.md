# Low-Re transition benchmark selected and executed in startup mode

Selected the supplied Eppler E387 transition tutorial from the SU2 v8.6.0
release bundle: Re=200,000, Mach=0.06, incidence=2 degrees, freestream
turbulence intensity=0.001 (0.1%). This known airfoil exercises the low-Re
transition capabilities needed before attempting custom-section polars.
Its inputs are benchmark-specific and do not approve those conditions for
the actual rotor. It does not address separated 20-50 degree operation yet.

Executed both original SST-LM and SA-LM model definitions at one thread,
with ITER reduced to 21 for a startup capability test. Both complete, export
finite forces and report both LM transition residuals. Configuration headers
still say version 7.5.0; they were retained unchanged from the v8.6.0 bundle,
not silently rewritten as newly authored 8.6.0 physics definitions.

No physical/model coefficients were fitted. The two turbulence-model runs
are separate supplied definitions, not interchangeable polar points. Their
startup force values are different and **not converged coefficients**. All
qualified Cl/Cd and actual-design metrics remain null.

## Reference execution mode matters

The supplied tutorials.py harness defaults these cases to `mpirun -n 2`.
Our Windows OpenMP package runs a single shared-memory thread. Therefore its
iteration-20 startup values are not an exact execution-mode reproduction of
the published parallel tutorial references. The earlier hydrofoil serial
regression is now verified separately; that success must not be extended
automatically to these transition models.

## Reproduction and scope

Run aero.su2_backend.run with the archived source config/mesh, iterations=21,
threads=1 and a new destination. The wrapper now replaces an existing
HISTORY_OUTPUT setting rather than adding a duplicate, and standardizes
CONV_FILENAME to history; these output-only changes do not alter model physics.
`python -m aero.su2_low_re` rebuilds the summary from archived histories.

Source URLs, hashes, binary identity, complete cases and solver logs are
retained. Mesh copies have identical content and are deduplicated by Git.
Large temporary restart/visualization files are not committed. License and
copyright context is preserved in the existing SU2 backend reference archive.

All 128 tests pass. Current milestone: applicable low-Re benchmark inputs
selected, transition models execute, no converged/physically validated polar
point released. See the [official transition guide](https://su2code.github.io/docs_v7/Setup-Guide-Transition/).

Next run the E387 benchmark to meaningful force/transition convergence,
compare appropriate measured or independently verified results, and check
wall resolution, mesh/domain and model/inflow sensitivity. Only after that
should custom-section CFD be promoted beyond import tests. The actual CAD,
approved rotation and aerodynamic-eligibility gates are unchanged.
