# Continuous CFL200 stationarity study

Completed 2026-11-19. The solver completes **301 uninterrupted updates** from the protected fresh301 state, ending at lineage602. All registered inner-solver and archive-integrity checks pass. The **original force/density/transition convergence screen fails**. No solver setting, aerodynamic coefficient, polar point or optimization label is promoted. All study workers have finished.

## What was tested

The preceding ten-update common-start check established short numerical feasibility of CFL200 at cap200 and target1e-6. This study tests whether that candidate reaches stationarity over the declared continuous budget, rather than merely showing larger transient changes.

The start is the original native input from `output/e387_fresh_convergence/20261118/continuous301/run`, not the ten-update pilot endpoint. The pilot's full ten-record history reproduces exactly. Only iteration budget301 and output frequency50 differ from the CFL200 pilot; fixed CFL200, cap200, LU-SGS, FGMRES, target1e-6, scalar factor1, flow update limit0.2, mesh, flux, SST-LM and physical conditions remain unchanged. The case runs in one solver invocation, with no intermediate restart.

The predeclared bounds are301 updates and10800 seconds, one thread. The existing five-consecutive-inner-target-miss/nonfinite/malformed guard is supplemented by automatic ten-record pilot-replay rejection. No guard or time limit triggers. Actual process wall time including import/output is4331.73 seconds, approximately72.20 minutes. The earlier99-minute figure was a short-batch cost estimate, not a predicted time to convergence.

The total lineage602 includes the earlier301-update source and this301-update run separated by a native restart and numerical-setting changes. It is not a602-update continuous history. This experiment does not include a long matched CFL20 control and cannot establish a comparative time-to-convergence speedup.

## Unchanged acceptance

The final300 records form three nonoverlapping100-record windows at completed branch updates2-101,102-201 and202-301. For each force coefficient, both the final-window range and maximum successive window-mean change are normalized by the absolute final-window mean, with floor0.001, and must be below0.1%. Worst final100 density log10 RMS must be at most-13. Both LM residuals must remain at most-6 throughout that window. These criteria and windows are unchanged.

| Check | Measured | Required | Result |
|---|---:|---:|---|
| Finite consecutive continuous records |301|301|pass|
| Flow/SST/LM inner-target misses |0/0/0|0/0/0|pass|
| Final100 CL relative span |5.9653%|<0.1%|FAIL|
| Final100 CD relative span |22.1976%|<0.1%|FAIL|
| Final100 CMz relative span |10.2222%|<0.1%|FAIL|
| Maximum successive CL window-mean change |8.4806%|<0.1%|FAIL|
| Maximum successive CD window-mean change |125.2355%|<0.1%|FAIL|
| Maximum successive CMz window-mean change |21.1292%|<0.1%|FAIL|
| Worst final100 density log10 RMS |-7.894740|<=-13|FAIL|
| Worst final100 LM intermittency log10 RMS |-5.975837|<=-6|FAIL|
| Worst final100 LM transition-Re log10 RMS |-1.454196|<=-6|FAIL|
| Combined numerical convergence screen |false|true|FAIL|

Intermittency ends below-6 but has a final-window excursion to-5.975837, so an endpoint-only check would miss that failure. The transition-Re residual remains much further above target. The final-window force spans independently fail even without considering the early transient's contribution to successive means.

Final100 diagnostic means CL/CD/CMz are0.5381005/0.0210872/0.0687008. These statistics are not accepted airfoil coefficients or physical unsteady averages. Smaller drag compared with an earlier numerical state is not an optimization result or proof of greater accuracy.

![Complete recorded force and residual histories](histories.png)

![Final100 force histories](late_forces.png)

Lift and moment change direction within the recorded history, while drag continues to change. These are steady-solver pseudo-iterations, not physical time. Their shapes do not establish physical unsteadiness, a physical oscillation period, multiple steady solutions or impossibility of eventual numerical convergence. Averaging them does not produce qualified URANS means or torque-ripple data.

## Wall-field evolution

Comparisons use2354 matching wall coordinates. Relative L2 changes are pointwise and normalized by the earlier field; they are not arc-length-weighted norms, physical errors or algebraic residuals. No fitted wall-change acceptance threshold is introduced.

| Field | Updates101 to201 | Updates201 to301 |
|---|---:|---:|
| Pressure coefficient |10.6982%|6.2549%|
| Skin-friction coefficient |31.5995%|20.1658%|
| LM intermittency |34.2980%|20.2371%|

These two interval changes shrink but remain substantial. Two observations do not establish an asymptotic rate or justify extrapolating the iterations needed for convergence.

![Saved wall-field changes](wall_changes.png)

## Inner solves, preserved states and verification

Flow linear iterations range68-87, below cap200. Every recorded flow/SST/LM inner solve meets the same1e-6 target. In this trial, the outer failure is not accompanied by binding the linear-iteration cap or recorded inner-target misses. This does not rule out other conditioning or discretization issues, and does not identify the nonlinear convergence cause.

Six native/wall checkpoint pairs are retained at local indices50/100/150/200/250/300, corresponding to branch updates51/101/151/201/251/301 and lineage352/402/452/502/552/602. All pass native-field finite and limited sign checks: positive density/energy/omega/transition-Re, nonnegative turbulent kinetic energy and positive exported wall pressure/temperature. These are not complete thermodynamic-admissibility, mesh-independence or physical-accuracy checks.

Final base native/wall files match the numbered300 files byte-for-byte. Frozen checkpoint histories match the corresponding prefixes of the final continuous history, with unchanged recorded hashes. The separate ten-record pilot receipt also matches the final prefix. Source and pilot hashes, common native input, fixed CFL200 and all consecutive counters are verified. Raw meshes are ignored by Git; the recoverable compressed mesh is retained.

A checkpoint-discovery bookkeeping bug was fixed during the study: history-only pilot receipts are now distinguished from numeric native-state receipts. A regression test covers that case. The fix affected the verifier, not the running solver, settings, guard mathematics or continuity. No solver restart was performed.

Six focused tests pass: three configuration/guard/checkpoint tests and three archive/scope tests. They cover permitted setting changes, automatic replay rejection, pilot-receipt handling, continuous counters, state lineage/hashes, frozen-prefix integrity, final identities and non-promotion. All three generated figures were visually inspected. Successful software and provenance checks do not imply aerodynamic validation.

## Decision and next work

The planned study is complete and its negative stationarity result is preserved. Higher CFL has demonstrated usable short and continuous inner-solve headroom, but has not delivered an accepted steady solution within this budget. No further continuation, CFL increase or threshold change is automatic.

The next useful diagnosis is to localize the density and transition residuals at the retained new endpoint before scheduling another long solve. Any export probe must use an isolated copy, reconcile its exported residual norms with its own recorded history and preserve the original endpoint. Regional residual dominance would identify where to investigate, not by itself prove a physical or numerical cause. A new recovery experiment needs an explicit mechanism, bounded cost and unchanged acceptance; another elapsed batch alone is not qualification.

Physical-condition matching, mesh/domain sensitivity and experimental comparison remain required after numerical convergence. Actual-section polars, qualified DMS, unsteady wake/torque histories and selected rotor CFD remain downstream. Steady AC remains deferred. The geometric baseline is preserved.

## Reproduce the retained analysis

```powershell
python -m aero.e387_high_cfl_long analyze output/e387_high_cfl_long/20261119/continuous301
python -m unittest discover -s tests -p 'test_e387_high_cfl_long*.py' -v
python -m tools.plot_e387_high_cfl_long output/e387_high_cfl_long/20261119/continuous301
```

Use `prepare <new-root>` and `run <new-root>` only for a separately declared new execution. Do not overwrite this archive or concatenate a later restarted history as part of this continuous run.
