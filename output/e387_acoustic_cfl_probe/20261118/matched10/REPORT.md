# Bounded acoustic-CFL feasibility test

Date: 2026-11-18. Two registered10-update E387 reference branches start from the same protected state1733. Flow CFL2 versus20 is the sole paired numerical-setting difference. Physics, scalar factor1, fixed adaptation policy, low-Mach preconditioning, cap80, tolerance1e-6, one thread and automatic history guard are unchanged. Both branches use the same native/wall-only output policy; removing the unused volume output is an identical I/O change from the source case.

## Purpose

The preceding source-algorithm reconstruction reproduces the selected local step and indicates acoustic/convective limitation throughout the saved state. This motivates testing larger flow-CFL headroom before a longer convergence experiment. It does not prove that the active local-step branch is the cause of nonlinear convergence failure. Higher flow CFL also changes coupled scalar pseudo-time stepping at factor1.

## Completed acceptance checks

Both branches complete10 consecutive finite history records with zero flow/SST/LM inner-target misses. Native and wall endpoints pass the limited finite/sign checks. Final base and numbered files match; local index9 maps to lineage1743. Initial native copies match the protected1733 source; source/audit identities remain unchanged. Configurations differ only in CFL_NUMBER.

| Observation | CFL2 control | CFL20 candidate |
|---|---:|---:|
| Completed updates |10|10|
| Flow linear iterations/update |35|47-48|
| Flow/SST/LM inner misses |0/0/0|0/0/0|
| Registered numerical feasibility |pass|pass|
| Final-five mean CD |0.143567651|0.140153439|
| Final-five mean density log10 RMS |-9.068490|-8.710212|
| Final-five mean transition-Re log10 RMS |-2.031991|-1.857523|

The first recorded minimum and maximum local time steps are each exactly10 times the control values, as expected for the same start and a tenfold fixed-CFL change without a binding maximum-step cap. This is an extrema observation at the initial shared state, not proof of identical ratios at every later node/state or physical-time equivalence.

## Interpretation and decision

CFL20 passes the declared short numerical feasibility check with linear iterations below cap80. Force evolution is larger over the fixed10-update budget, while density and transition residual levels are higher during the candidate transient. Smaller drag does not constitute a turbine performance gain or prove movement toward the correct steady solution. Changing pseudo-time settings does not change the intended physical benchmark problem.

No time-to-convergence speedup is established. Neither10-record history can satisfy the unchanged three100-window force/residual screen, and no aerodynamic coefficient, polar, optimizer label or production-default setting is promoted. The positive feasibility flag permits consideration in a further controlled convergence experiment; it is not aerodynamic qualification or a guarantee of future linear headroom.

Next predeclare a continuous guarded convergence study with late native/wall snapshots and the original force/density/transition criteria. Use a common native start if comparing settings, do not concatenate restarted histories as one uninterrupted run, and preserve failures or later cap binding. A longer CFD budget should test stationarity, not merely demonstrate continued movement.

## Verification and reproduction

Four focused configuration/provenance tests pass, covering allowed changes/negative inputs, common starts, preserved source hashes, exact sole paired setting change, honest feasibility flags and explicit non-promotion. The figure was visually inspected. Source, spectral-audit, executable and mesh identities are pinned in experiment.json; run metadata, complete histories and native/wall endpoints are retained. These checks establish bounded numerical consistency, not physical accuracy.

Use python -m aero.e387_acoustic_cfl_probe prepare <new-root>, then its run command and python -m tools.plot_e387_acoustic_cfl <root>. Raw mesh copies are ignored and recoverable from archived compressed files. The previous spectral package separately passed five analytic/provenance checks.
