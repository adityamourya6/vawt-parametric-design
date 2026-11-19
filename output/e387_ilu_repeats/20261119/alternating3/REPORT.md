# Repeated serial ILU timing verification

Completed 2026-11-19. All six ten-update runs and all three numerical comparisons are valid. **ILU has lower measured wall time in every pair, with a median paired reduction of17.1668%. The prospective20% timing screen fails.** No production default or aerodynamic label is promoted. All study workers have finished.

## Question and prospective decision

The previous single serial pair measured23.4808% lower ILU time, while its flow iteration count increased. That experiment's original joint count/time screen failed and remains unchanged. This new experiment uses runtime directly as the cost outcome, with iteration count descriptive. Its protocol and inputs were committed before execution.

New selection requires three valid pairs, ILU faster in each pair and median paired `ILU_seconds / LU_seconds <=0.8`. Every run must meet the unchanged inner tolerance and numerical integrity requirements. Each pair must meet the existing operational consistency limits: maximum force-history absolute difference1e-5, maximum noncoordinate native-field relative L2 difference1e-4 and maximum paired wall Cp/Cf pointwise relative L2 difference1e-3. These are short numerical consistency screens, not physical error bounds.

## Procedure

Six solver invocations run strictly serially, with orders:

1. LU-SGS then ILU0.
2. ILU0 then LU-SGS.
3. LU-SGS then ILU0.

Three pairs provide partial counterbalancing: two LU-first pairs and one ILU-first pair. The two orders are not represented equally. This limited sample does not support a reliable confidence interval or a universal speedup claim.

Every invocation starts from the same protected native state at completed fresh lineage301 in `output/e387_fresh_convergence/20261118/continuous301/run`. No run starts from another attempt's endpoint. The only paired configuration difference is `LINEAR_SOLVER_PREC=LU_SGS/ILU`. Both explicitly use fill0, FGMRES, target1e-6, cap80, fixed CFL20, one thread and the same mesh, flux, SST-LM and physical conditions. Each attempt has ten updates, a300-second bound and the existing five-consecutive-inner-miss/nonfinite/malformed guard. No guard or timeout triggers.

Timing uses `perf_counter` around the identical backend invocation, including import/output, excluding subsequent compressed-mesh copying and analysis. Run order and nonoverlap are retained in `pairXX/execution.json` and checked in the aggregate analysis. The initial process inventory found no other SU2 worker. Unrelated host activity was not isolated; version-control backup activity also was not excluded from the host during campaign transitions. Treat these as measurements of this workflow, not a dedicated-machine benchmark.

## Recorded times

| Pair | Execution order | LU-SGS seconds | ILU0 seconds | ILU/LU ratio | Paired time reduction |
|---|---|---:|---:|---:|---:|
|1|LU then ILU|67.14178|55.25427|0.822949|17.7051%|
|2|ILU then LU|66.50303|55.20163|0.830062|16.9938%|
|3|LU then ILU|66.21851|54.85092|0.828332|17.1668%|

The primary statistic is the median of the three **paired ratios**,0.8283322, giving17.1668% reduction. It is not a ratio of the separately calculated method medians. Descriptive minimum/median/maximum times are66.2185/66.5030/67.1418seconds for LU-SGS and54.8509/55.2016/55.2543seconds for ILU.

ILU is faster in both observed order types, and all three repeated reductions are below20%. This reproduces a smaller cost difference than the earlier23.48% observation. It does not establish why the earlier run took longer or rule out uncontrolled host effects.

![Repeated timings and paired runtime ratios](timings.png)

## Numerical checks

- All six cases complete ten finite consecutive records, fixed CFL20 and zero flow/SST/LM inner-target misses.
- Each case's entire recorded ten-update history exactly reproduces the previous same-preconditioner history. Iteration counts are therefore also unchanged:490 total flow iterations for every LU-SGS run and514 for every ILU run.
- All endpoint native/wall states pass the limited finite/sign checks at lineage311. Final base and numbered native/wall identities match, and all native inputs match the common source.
- All three pairs satisfy the numerical consistency limits. Across pairs the maximum force-history difference is2.451e-7, the largest native-field relative L2 difference2.335e-7 and the maximum wall Cp/Cf relative L2 difference2.565e-7.
- Protected source and previous-experiment hashes remain unchanged. The earlier experiment and its failed joint-screen decision are preserved.

Iteration count is not equal-cost work across different preconditioners: ILU uses4.898% more flow iterations here while taking less recorded wall time. The prospective runtime decision does not reject ILU merely for using more iterations. It fails because its median runtime reduction is below the declared20% materiality threshold. That threshold is an operational decision, not a boundary between correct and incorrect solvers.

## Decision and remaining project blocker

The result is a consistent observed17% lower short-run ILU wall time in these three pairs, with numerically consistent trajectories. It is insufficient for promotion under the registered20% screen. No threshold is adjusted after observing the results, and no universal ILU disadvantage is inferred.

This closes the planned timing verification; more repetitions are not automatically scheduled to chase the threshold. The numerical histories reproduce the prior trajectories rather than demonstrate a remedy for outer force/residual drift. Ten-update attempts cannot meet the original three100-window convergence screen. The source state remains an unconverged reference-airfoil state, and no timing result qualifies its coefficients.

The next convergence experiment needs a separately supported mechanism, bounded computational budget and the original force/density/transition acceptance. Do not spend another long-run budget solely because an update is cheaper. Physical matching, mesh/domain sensitivity and experimental comparison still follow numerical convergence; actual-section polars, qualified DMS, unsteady wake/torque histories and selected rotor CFD remain downstream. Steady AC remains deferred.

## Verification and reproduction

Six focused tests pass: four policy tests cover paired-runtime selection, failed/slow-pair rejection, insufficient material benefit and invalid timings; two archive tests verify common starts, exact trajectory replay, endpoint provenance, recorded durations, protected prior artifacts and non-promotion. The figure was visually inspected. A successful software or timing check does not imply aerodynamic validation.

```powershell
python -m aero.e387_ilu_repeats analyze output/e387_ilu_repeats/20261119/alternating3
python -m unittest discover -s tests -p 'test_e387_ilu_repeats*.py' -v
python -m tools.plot_e387_ilu_repeats output/e387_ilu_repeats/20261119/alternating3
```

For a new execution, prepare a new root and invoke `run <root> 1`, then2, then3 serially. Existing directories reject overwriting. Native references, complete histories, execution/timing metadata, configs, compressed meshes, tagged-source excerpts and per-pair/aggregate analyses are retained. Raw mesh copies are ignored by Git.
