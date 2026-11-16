# Preconditioned cap80 probe: inner targets recovered over five updates

The bounded five-update probe completes from the exact same702-update state as the existing preconditioned cap20 branch. It starts from that branch's immutable restart_input.dat, not its802-update endpoint. Only LINEAR_SOLVER_ITER changes20 to80; ITER changes100 to5 to bound the probe. The1e-6 target, LOW_MACH_PREC=YES, fixed CFL2, one thread, flux, mesh, physical inputs and reference values are unchanged. The hypothesis and computational bound were recorded before launch.

| Branch update | Flow iterations, cap80 | Flow log10 relative residual | Target |
|---|---:|---:|---|
| 1 | 68 | -6.051036 | PASS |
| 2 | 63 | -6.035533 | PASS |
| 3 | 60 | -6.103748 | PASS |
| 4 | 59 | -6.036736 | PASS |
| 5 | 58 | -6.013517 | PASS |

All five flow, turbulence and transition inner targets pass. The native175,775-point endpoint is finite. The cap20 comparison missed the flow target at each of these matched updates. This establishes that the larger budget can recover the requested inner tolerance over this short interval. It does not establish sufficient budget at later states, a more accurate physical model, or nonlinear convergence.

Large force excursions persist with the recovered targets: cap80 CL rises from3.96825 to19.26131 and CD from10.23833 to16.06292 across these five samples (CD peaks17.44684). Maximum matched-record cap80-minus-cap20 absolute differences are0.280204 for CL,0.0689470 for CD and0.195098 for CMz. These are differences between numerical iterates, not errors against experiment. Therefore, recovering the inner targets alone has not removed the early excursions. Do not attribute all of the prior oscillation to the cap20 misses or interpret steady pseudo-iterations as physical time.

The five-record history is insufficient for the original three100-window criterion, which remains unchanged. No coefficient or setting is promoted. qualified_coefficients=null and physical/actual-design eligibility remains false. This is a successful diagnostic, not a validated evaluator.

Three focused low-Mach comparison/probe tests pass. The new probe test checks the702-state input hash, protected control files, option isolation, unchanged tolerance, first density residual consistency, every matched record and inner-target count, finite checkpoint replay and false release flags. Effective case, full history, logs, wall export, compressed mesh and initial/final checkpoints are retained. There is no cap20 five-update endpoint, so no matched five-update wall/state difference is claimed.

Next use the recovered inner-solve budget for a separately bounded longer preconditioned study, recording actual target misses throughout and enough consecutive history for the original policy before any numerical acceptance. Select the run budget explicitly because80 is a cap, not a guaranteed future requirement. This remains an investigation of numerical settling; cause, mesh/domain/inflow matching, experimental accuracy and actual CAD polar coverage remain unqualified. The alternative of continuing the unpreconditioned control remains available; no evidence here establishes a fastest method at fixed accuracy. AC remains deferred.
