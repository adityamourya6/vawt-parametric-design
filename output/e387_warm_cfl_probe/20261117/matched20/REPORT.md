# Matched warm-start flow-CFL probe

Date: 2026-11-17. Registered by output/e387_flow_step_audit/20261117/audit.json before execution. Both branches restart from identical native state 1409. Only CFL_NUMBER differs between paired configurations; physics, scalar ratio 1, low-Mach preconditioning, cap 80, tolerance 1e-6 and one-thread execution are unchanged. Each runs 20 updates under the existing history guard and a 1200-second operational budget.

## Completed checks

Both batches completed with 20 consecutive finite history records. No flow, SST or LM inner-target misses occurred. Native and wall endpoints are finite and satisfy the limited recorded sign checks. Final base and numbered endpoint files match by hash; local index 19 maps to 20 completed branch updates and lineage 1429. Protected source hashes remain unchanged; all initial native copies match the same source hash. No CAD files were changed.

| Observation | CFL 2 | CFL 5 |
|---|---:|---:|
| Measured process seconds, including import/output | 111.27 | 139.28 |
| Flow linear iterations per update | 32 | 39-40 |
| Initial minimum local dt | 2.681716344e-6 | 6.704290860e-6 |
| Initial maximum local dt | 1.062390656 | 2.655976640 |
| Source-to-end Cp relative L2 change | 0.4931% | 1.1379% |
| Source-to-end vector Cf relative L2 change | 0.9403% | 2.3072% |
| Source-to-end wall intermittency relative L2 change | 0.8260% | 2.0292% |
| Last-ten mean density log10 RMS | -9.04417 | -8.95908 |
| Last-ten mean transition-Re log10 RMS | -1.90277 | -1.85102 |
| Last-ten mean CD | 0.16165347 | 0.16007109 |

The initial recorded minimum/maximum time steps scale by 2.5 within printed precision, consistent with the tagged-source same-state unclipped scaling. These global extrema do not establish every node's limiting term or exact local time-step ratios throughout the runs. Fixed scalar ratio means the change also affects coupled scalar stepping.

## Interpretation and decision

CFL 5 passes this short numerical feasibility probe and produces larger field/force evolution in 20 updates. It costs about 25.2% more wall time in this single serial measurement and gives higher density/transition-Re residual levels than the control. Larger movement, lower drag, or a larger pseudo-step is not proof of improvement toward a correct steady solution. No physical-time equivalence or speedup in time-to-convergence is established. Neither branch has enough history for the unchanged three-window screen; neither is aerodynamically qualified.

Do not promote a setting or coefficient from this result. Next use a longer, predeclared matched-start comparison if pursuing the acceleration hypothesis, with retained late wall/native windows and the same guards/targets. A continuation only of the faster-changing candidate would not provide an equally controlled time-to-stationarity comparison. Mesh/domain and experimental validation remain later gates even if numerical convergence is obtained. Actual-section polars and DMS/wake optimization data remain unreleased.

## Reproducibility and review

Run `python -m aero.e387_warm_cfl_probe <new-output-directory>` and then `python -m tools.plot_e387_warm_cfl <new-output-directory>`. experiment.json pins source/audit/binary/mesh hashes, declared budgets and settings; per-case metadata retains process status and force/residual history. comparison.json holds paired configuration differences, endpoint identity/sign checks, source hashes and explicit non-promotion flags. Ignored decompressed mesh copies can be recovered from each archived mesh.su2.gz.

Two archived-pair tests pass, checking common starts, the sole paired setting change, counter mapping, finite/sign endpoints and prohibition of short-probe release. Two backend and two guard regression tests also pass, including child termination and nonfinite-history failure metadata. The comparison figure was visually inspected. The preceding near-wall audit's two tests pass. None of these software checks substitutes for physical validation.
