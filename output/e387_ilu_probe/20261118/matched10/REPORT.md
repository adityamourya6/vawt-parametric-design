# Matched-state ILU0 efficiency diagnostic

Completed 2026-11-18. Both branches pass the registered numerical-feasibility and short-trajectory consistency checks. The **joint efficiency-candidate screen fails**: ILU reduces the measured single-pass wall time, but does not reduce the flow linear-iteration count. No production setting or aerodynamic label is promoted.

## Reason for this test

The preceding continuous301-update fresh and warm studies meet inner targets but fail the outer force/density/transition convergence screen. Their runtime is a practical obstacle to further bounded qualification. This test asks whether the same implicit systems can be solved more economically. It does not test a new airfoil, flux, physical model, CFL or outer-convergence remedy.

Tagged SU2 v8.6.0 source reads `LINEAR_SOLVER_PREC`, constructs the selected preconditioner and passes it to FGMRES along with the intended matrix-vector operator, RHS, solver target and iteration cap. Zero-fill ILU and LU-SGS are supported choices. The tagged ILU fill default is0. Three source-file identities and line-numbered excerpts are archived in `tagged_sources.json`. This is source-path correspondence, not an instrumented comparison of every runtime matrix entry or an independent proof of binary/source equivalence.

## Preregistered procedure

Both cases start from the identical protected native endpoint at completed fresh lineage301:

`output/e387_fresh_convergence/20261118/continuous301/run/restart_flow.dat`

Each runs ten consecutive updates, one thread, with a300-second bound and the existing five-consecutive-inner-miss/nonfinite/malformed guard. LU-SGS runs first, ILU second, serially. The final configurations differ only in `LINEAR_SOLVER_PREC=LU_SGS/ILU`. Both explicitly set `LINEAR_SOLVER_ILU_FILL_IN=0`; FGMRES,1e-6 target, cap80, CFL20, scalar factor1, mesh, flux, SST-LM and all physical conditions remain unchanged. Identical restart/budget/output changes apply to both source configurations.

Candidate status requires all of the following, declared in `experiment.json` before execution:

- Ten finite consecutive records, zero flow/SST/LM target misses, fixed CFL20, finite/sign endpoint, exact base/final-numbered identities and unchanged inputs.
- Maximum paired force-history absolute difference at most1e-5.
- Maximum noncoordinate native-field relative L2 difference at most1e-4.
- Maximum paired wall Cp/Cf pointwise relative L2 difference at most1e-3.
- At least20% fewer flow linear iterations **and** at least20% lower single-pass wall time.

The consistency limits and material-benefit cutoffs are operational screens, not physical error tolerances derived from1e-6 linear residual or a statistical timing uncertainty model. They are not fitted after seeing the results. Flow iteration count is an effort proxy, not a measurement of total arithmetic or runtime cost across different preconditioners.

## Results

| Observation | LU-SGS | ILU0 |
|---|---:|---:|
| Completed updates |10|10|
| Flow/SST/LM inner-target misses |0/0/0|0/0/0|
| Flow linear iterations/update |49|51-52|
| Total flow linear iterations |490|514|
| Process wall seconds, including import/output |93.9532|71.8922|
| Limited native/wall finite/sign checks |pass|pass|
| Base native/wall equal numbered endpoint |yes/yes|yes/yes|
| Ending lineage update count |311|311|

ILU has23.4808% lower measured wall time in this pair, while its flow iteration count is4.8980% higher. Different preconditioners have different setup/application costs, so these observations are not contradictory. The single ordered pair does not separate a repeatable preconditioner benefit from startup, caching or other system-load/order effects. No causal or repeatable speedup estimate is established.

| Paired consistency metric | Measured | Registered maximum |
|---|---:|---:|
| Maximum CL history absolute difference |2.4510e-7|1e-5|
| Maximum CD history absolute difference |5.6670e-8|1e-5|
| Maximum CMz history absolute difference |1.8200e-8|1e-5|
| Largest native-field relative L2 difference (turbulent kinetic energy) |2.3345e-7|1e-4|
| Wall Cp relative L2 difference |2.5647e-7|1e-3|
| Wall Cf relative L2 difference |2.6017e-8|1e-3|

The short trajectories meet all registered consistency limits. Each endpoint at local index9 is finite and passes the limited density/energy/turbulence/wall sign checks. These checks are not a full thermodynamic or physical-accuracy proof. Both native inputs match the protected source byte-for-byte, all source identities remain unchanged, and final base native/wall files match the numbered endpoint files.

![Recorded flow iterations and single-pass wall times](effort.png)

## Decision and limits

The count-reduction arm of the declared joint screen fails, so `promising_efficiency_candidate=false` remains the recorded result. The runtime observation is retained alongside that result; it is not suppressed because the screen fails. Neither a universal ILU disadvantage nor a reliable speedup is established. No tolerance, count threshold or selection rule is changed retrospectively.

If computational-cost validation is pursued next, preregister repeated, order-balanced serial timing runs from this same input. Assess wall time directly, keep inner targets and consistency checks, and treat iteration counts as descriptive cost information rather than assuming equal cost per iteration across preconditioners. A new timing criterion would be a prospective protocol, not a reinterpretation of this experiment. Only a repeated benefit would justify considering a longer bounded convergence study with that numerical setting.

This ten-update test cannot satisfy the original three100-window force/density/transition screen, and reducing the cost of an update does not establish outer convergence. The reference convergence route remains unresolved. Actual-section polars, qualified DMS, unsteady wake/torque-history validation and selected rotor CFD remain downstream. AC remains deferred. Geometry and physical models are preserved.

## Verification and reproduction

Four focused configuration/decision/archive tests pass. They check the sole paired setting difference, unchanged targets, rejected unsupported/duplicate choices, the inability of iteration count alone to pass, common native starts, saved-state provenance, feasibility and honest candidate/physical flags. The figure was visually inspected. Configurations, complete histories, timing/run metadata, source excerpts, force breakdowns, compressed meshes and native/wall states are retained.

```powershell
python -m aero.e387_ilu_probe analyze output/e387_ilu_probe/20261118/matched10
python -m unittest discover -s tests -p 'test_e387_ilu_probe*.py' -v
python -m tools.plot_e387_ilu_probe output/e387_ilu_probe/20261118/matched10
```

Use `prepare <new-root>`, `run <new-root>` and `analyze <new-root>` for a new execution. Do not overwrite this archive.

Primary sources: [tagged linear-solver dispatch](https://github.com/su2code/SU2/blob/v8.6.0/Common/src/linear_algebra/CSysSolve.cpp#L1455), [tagged option registration](https://github.com/su2code/SU2/blob/v8.6.0/Common/src/CConfig.cpp#L2003), [tagged configuration template](https://github.com/su2code/SU2/blob/v8.6.0/config_template.cfg#L1743), and [official linear-solver documentation](https://su2code.github.io/docs_v7/Linear-Solvers-and-Preconditioners/). The tagged artifacts govern this version-specific experiment; current documentation is contextual guidance.
