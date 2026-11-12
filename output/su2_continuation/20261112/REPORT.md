# Longer E387 continuation: 5,004 updates, transition stall identified

Completed 2,001 additional steady updates from the 3,003-update checkpoint.
Global indices are 0-5003; raw block-local indices remain 0-2000. The only
case-option change is ITER=1001 to ITER=2001. Mesh, model, fluid, numerical
settings, single-thread execution and acceptance limits remain unchanged.
The restart input matches its source checkpoint and is separate from the
new output checkpoint. Pseudo-time/CFL initialization is not claimed to be
bitwise continuous across restarts.

![Joined history; latest restart is dotted](sst_lm_block4/stitched_convergence.png)

## Final three-window numerical screen

| Check | Result | Requirement | Outcome |
|---|---:|---:|---|
| Cl successive mean-window change | 0.09698% | <0.1% | Pass |
| Cl final-window span | 0.09820% | <0.1% | Pass |
| Cd successive mean-window change | 0.76890% | <0.1% | Fail |
| CMz successive mean-window change | 0.12698% | <0.1% | Fail |
| Worst final-window density log10 RMS | -11.1582 | <=-13 | Fail |
| Worst final-window LM log10 RMS | -2.3674 | <=-6 | Fail |

The screen uses three nonoverlapping 100-iteration windows. Diagnostic means
are Cl=0.61342679, Cd=0.01115929, CMz=0.07946843. They are not qualified polar
coefficients. Passing lift alone does not establish a settled solution.

Drag-window change improved from 2.3546% to 0.7689%. However, the final-window
mean LM_2 residual worsened by 0.291 log10 orders relative to the preceding
block. Its late rebound is visible in the full history. Moment stationarity
also no longer passes. The longer block therefore provides evidence for a
targeted numerical diagnostic rather than indefinitely adding unchanged runs.

## Monitoring and provenance

The live reader drops only an unfinished trailing CSV record; complete invalid
or nonfinite records remain errors. Completed-run ingestion stays strict.
The case-comparison guard now recognizes a positive integer iteration cap as
run control and still rejects changes to solver/CFL/physical settings in the
main continuation path.

Raw local and 5,004-row global histories, input identities, native restart
input/output, source hashes and the inspected plot are retained. All 144 tests
pass, including longer-cap guards and the separate single-control sensitivity
guard. Tests passing does not turn the failed CFD convergence screen into a
pass. CAD and approved rotation remain unchanged.

The original NASA E387 measured reference was prepared independently during
this run. It has not been interpolated or used to fit the solver settings.
Its matching prerequisites are in references/aero/e387_nasa_tm4062/README.md.
No experimental agreement is claimed for this unconverged solution.

## Next controlled step

Two short forks from this same checkpoint test CFL_ADAPT=YES versus NO while
retaining CFL_NUMBER=1 and every other common setting. Each has 301 iterations
and one thread. Their input identity and single-factor difference must be
verified, and their results remain separate from this main history. Disabling
adaptation can flatten force histories simply by slowing pseudo-time advance;
residual qualification remains required. No repair or setting change to the
main trajectory is accepted by preparing these forks.

Reproduce the longer block with aero.continue_e387.continue_run(...,
iterations=2001), then aero.su2_continuation_report.report(previous,current).
Every destination must be new. Physical reference agreement, mesh independence
and actual-design polars remain downstream of numerical qualification.
