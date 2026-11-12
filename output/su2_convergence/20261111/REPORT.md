# Extended E387 convergence run: target not yet achieved

Ran the supplied SST-V1994m / Langtry-Menter E387 case for 1,001 steady
iterations on one thread. Kept original Mach=0.06, Re=200,000, incidence=2
degrees, transition/inflow assumptions, mesh and numerical scheme. The changes
were the bounded iteration cap and history output. The supplied config permits
100,000 iterations; this checkpoint is not an exhaustive convergence attempt.
The solver exited normally at the cap, not because the declared checks passed.

![Full force and residual histories](sst_lm_1001/convergence.png)

## Declared steady-history screen

Three nonoverlapping 100-iteration windows, requiring force mean changes and
final-window span below 0.1% for Cl, Cd and CMz. Relative normalization uses
max(abs(final mean),0.001), to avoid division by near-zero coefficients.
Density log10 RMS must be <= -13 (original tutorial target); both LM equation
log10 RMS values must be <= -6 across the final window. The transition and
stationarity limits are explicit engineering screens, not physical validation
criteria or universal solver requirements.

| Quantity | Result | Screen |
|---|---:|---:|
| Largest successive Cl window-mean change | 3.353% | <0.1% |
| Largest successive Cd window-mean change | 12.421% | <0.1% |
| Largest successive CMz window-mean change | 1.009% | <0.1% |
| Worst density log10 RMS in final window | -9.2445 | <= -13 |
| Worst LM log10 RMS in final window | -0.9455 | <= -6 |

Result: **all force stationarity checks and the residual checks fail**. Lift
oscillations decay, but drag and transition remain evolving. Final-window
means are diagnostic values only; qualified coefficients and rotor metrics
remain unavailable. A visually flattening force curve does not override this.
The data do not establish a solver defect or impossibility of convergence.

## Wall and mass-flow diagnostics

Created independent output probes from the first scheduled 500-step checkpoint
and the final checkpoint, each with one additional steady update. The main run
was not modified. Final-probe maximum y+ is 0.35141 at 824 wall points; no wall
point exceeds 1. The first checkpoint probe's maximum was 0.41475. These are
encouraging wall-spacing observations at unconverged states, not converged
mesh acceptance or demonstrated transition-location independence.

The final probe enables Farfield MARKER_ANALYZE and exports signed net mass
flow +0.00037300355 in solver dimensional mass-flow units per unit span.
This establishes the monitoring route. A normalized inlet/outlet balance and
acceptance threshold have not been established, so the mass-balance gate stays
false. Density residual reduction is not treated as a global balance check.

The surface CSV format exposed solution variables but not y+; legacy ASCII
surface Paraview output contains primitive wall fields and is used here.
An attempted SU2_SOL-only export failed (missing coordinates in the restart);
its logs and subsequent corrected CFD-output route are retained. Only the
SST-LM steady restart path is tested; no unsteady-restart correctness is implied.

## Reference comparison scope

The [published SU2 LM validation setup](https://su2code.github.io/vandv/LM_transition/)
lists different model/numerical/inflow details from parts of this supplied
tutorial and states that its E387 mesh study was not performed. It is useful
context, not a matched physical validation target for these unconverged data.
Match model variant, turbulence/transition inputs and coefficient conventions
before comparing curves. In particular, avoid confusing turbulence-intensity
fractions with percentages. For future custom-section Cm export, account for
the shared kernel's positive nose-up convention rather than blindly copying
SU2's signed +Z moment coefficient.

## Evidence, reproduction and next action

The final restart and one shared first-checkpoint restart are deliberately
retained as continuation/probe inputs, with hashes; other duplicate restart
files and temporary flow outputs are excluded. No accepted polar point exists.
All 132 tests pass, including stationarity rejection, finite wall-field parsing
and separation of wall/force/physical gates. Source identities are in manifest.

Reproduce the bounded main experiment using aero.su2_backend.run, the prior
E387 config/mesh, iterations=1001, threads=1 and a new destination. Reassess
with `python -m aero.su2_convergence RUN_DIRECTORY` and render using
`python -m aero.plot_su2_convergence RUN_DIRECTORY`. Probe inputs record their
extra update and checkpoint hash. Both saved checkpoints permit continuation
without rerunning startup. Solver output bytes are preserved in Git.

Next continue the existing solution and inspect transition/force trends over
longer windows, recording steady restart offsets. If progress stalls, perform
a controlled numerical sensitivity study rather than relaxing thresholds to
declare success. A finer mesh/reference comparison is deferred until the
baseline state is numerically settled. Custom-section polar release and CAD
power evaluation remain gated. CAD and approved rotation are unchanged.
