# E387 transition residual stall audit

## Scope

This is an offline audit of the saved bounded-CFL and continuation histories. No solver run, CAD edit, or change to the convergence thresholds was made.

## What the histories identify

The case uses `SOLVER=RANS`, `KIND_TURB_MODEL=SST`, and `KIND_TRANS_MODEL=LM`. Its screen-output request lists `RMS_INTERMITTENCY` followed by `RMS_RE_THETA_T`; the CSV records the corresponding transition residual slots as `rms[LM_1]` and `rms[LM_2]` in that order. The analysis keeps the generic `LM_1`/`LM_2` labels in results because those are the saved history names.

The matched 301-update bounded-CFL run (5,004-update source checkpoint, `LINEAR_SOLVER_ITER=5`) ended with `rms[LM_1] = -5.3672`, `rms[LM_2] = -2.5273`, and `rms[Rho] = -11.2104` (base-10 log RMS values). Its final 100 samples had maxima of approximately -5.367, -2.523, and -11.207, respectively. `LM_2` is the dominant stalled transition residual; density is also above the declared -13 limit.

The additional 1,001-update continuation moved the maximum transition residual only from -2.5235 to -2.5493, while density remained near -11.2. Drag's successive 100-sample window means still changed by 0.252%, above the local 0.1% screen. Extending this schedule further without a changed hypothesis is not justified.

In the matched 301-update `LINEAR_SOLVER_ITER=10` trial, the transition linear solver still reported two iterations at displayed samples, the configured cap of 5 was therefore not binding, and the dominant transition residual ended at -2.3348. Density ended at -11.1530 and force stationarity also failed. Raising this cap again is not a supported next experiment.

## Interpreting the apparent solver contradiction

The transition linear solve converges to a small reported inner linear residual (about log10 -10 in the bounded-CFL log), but that is not the same quantity as the nonlinear equation-history residual `rms[LM_2]`, which remains near log10 -2.5. The inner solve is reaching its own tolerance in two iterations; the outer transition equation residual is the unresolved quantity. This explains why increasing the inner-iteration cap did not address the observed stall.

## Acceptance-screen status

The current local screen uses three 100-sample windows, a 0.1% relative force span/drift limit, a density log10 RMS limit of -13, and a transition log10 RMS limit of -6. Those values are explicit project screening policy in `aero/su2_convergence.py`; the saved evidence does not establish that they are universal SU2 convergence requirements or link them to an uncertainty budget. Keep them unchanged for these comparisons, but document and validate their rationale before using them to qualify a polar. Do not loosen them simply to make this run pass.

## Next investigation

Before another solver-parameter sweep, audit the E387 case setup against its benchmark source: Reynolds and Mach inputs, freestream turbulence intensity, transition-model selection, wall treatment and near-wall resolution, and the restart's transition fields. Then define a convergence/qualification gate from benchmark agreement, force stability, conservation checks, and documented numerical uncertainty. Only after that audit should a single targeted solver experiment be selected.

## Validation limits

This audit establishes which saved residual and force checks fail and why the tested iteration cap was not active. It does not validate the mesh, transition physics, benchmark agreement, polar coefficients, or VAWT performance.
