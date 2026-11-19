# Continuous freestream E387 convergence test

Completed 2026-11-18. The registered experiment is complete; no solver remains active.

## Outcome

The fresh-start case completes **301 uninterrupted updates** at fixed CFL20. It exactly reproduces the three-record startup pilot and passes the limited finite/sign, input-integrity and inner-solver checks. It **fails every declared force-stationarity criterion and both density/transition residual criteria**. Starting again from freestream has not produced an accepted converged solution within this budget. No aerodynamic coefficient, polar point, production setting or optimization label is released.

This is a negative convergence result within a fixed budget, not proof that the configuration cannot eventually converge. It does not identify a root cause, show physical unsteadiness or establish multiple steady solutions. Both fresh and archived warm trajectories are unconverged.

## Controlled procedure

The case begins from freestream with `RESTART_SOL=NO`, no native input file and iteration offset0. The three-update pilot endpoint is not appended. The source configuration is `output/e387_initialization_probe/20261118/fresh_warm3/fresh/case.cfg`; only `ITER=301` and output frequency50 change from that pilot. Mesh, executable, physics, gradient/flux methods, low-Mach preconditioning, CFL20, scalar factor1, flow update limit0.2, linear cap80 and target1e-6 remain unchanged.

The archived warm301 case at `output/e387_acoustic_cfl_long/20261118/matched301/cfl20` has the same final configuration apart from `RESTART_SOL=YES`. It starts from protected state1733 and ends at2034. This fresh case starts at0 and ends at301. Comparing their branch-update histories examines initial-state sensitivity; it does not match physical time, prior numerical work or starting state, and cannot establish a common-state speedup or independent accuracy.

The predeclared bounds are301 updates and5400 seconds, one thread, with the existing automatic nonfinite/malformed/five-consecutive-inner-target-miss guard. The case exits normally with `batch_completed`; no guard or timeout triggers. No settings or acceptance criteria change during the run.

## Original acceptance and numerical results

The final300 records are split into nonoverlapping windows at completed branch updates2-101,102-201 and202-301. For each coefficient, the final-window range and the maximum successive window-mean change are divided by the absolute final-window mean, with normalization floor0.001. Both must be below0.1%. Density log10 RMS must remain at most-13 in the final100; both LM residuals must remain at most-6 throughout that window. These thresholds are unchanged.

| Criterion | Fresh301 | Archived warm301 | Required |
|---|---:|---:|---:|
| Consecutive continuous records |301|301|301|
| Flow/SST/LM inner-target misses |0/0/0|0/0/0|0/0/0|
| Final100 CL relative span |11.7649%|2.9851%|<0.1%|
| Final100 CD relative span |23.9313%|15.7252%|<0.1%|
| Final100 CMz relative span |5.3747%|0.9073%|<0.1%|
| Maximum successive CL window-mean change |15.5778%|10.6332%|<0.1%|
| Maximum successive CD window-mean change |245.0812%|31.7212%|<0.1%|
| Maximum successive CMz window-mean change |55.7488%|5.8251%|<0.1%|
| Worst final100 density log10 RMS |-8.964125|-8.834124|<=-13|
| Worst final100 transition log10 RMS |-2.053505|-2.168470|<=-6|
| Numerical convergence screen |FAIL|FAIL|pass|

The transition row reports the larger LM residual over both variables and the entire final100 window. The fresh case's early transients affect the successive-window-mean criterion, especially drag; the final-window spans independently fail without those early samples. The policy is not altered to remove an unfavorable startup window.

Final100 fresh diagnostic means CL/CD/CMz are0.528949/0.111746/0.088489, versus0.587280/0.082002/0.089758 for the archived warm case. These are unconverged statistics, not accepted airfoil coefficients or a turbine-performance comparison. The smaller warm drag does not establish greater accuracy.

![Full recorded histories, including startup](histories.png)

![Final100 force histories, with startup omitted only from this view](late_forces.png)

Both views are retained because the full startup range obscures the substantial late force drift. The zoomed figure does not remove records from the assessment.

## Saved wall-field evolution

Each interval spans100 updates and uses2354 identical wall coordinates. Norms are pointwise relative L2 changes, normalized by the earlier saved field; they are not arc-length-weighted norms, physical errors or algebraic residuals. They have no newly fitted acceptance threshold.

| Field | Fresh101 to201 | Fresh201 to301 | Warm201 to301 |
|---|---:|---:|---:|
| Pressure coefficient |20.0056%|15.8149%|7.0220%|
| Skin-friction coefficient |34.3297%|22.4779%|14.7278%|
| LM intermittency |31.5479%|19.9727%|11.2670%|

Fresh changes shrink between the two measured intervals but remain substantial. Two interval observations do not establish an asymptotic convergence rate or justify extrapolating a time to convergence.

## Integrity, work and verification scope

All six saved native/wall states at local indices50/100/150/200/250/300 correspond to completed updates51/101/151/201/251/301. They pass the limited native-field finite and sign checks: positive density/energy/omega/transition-Re, nonnegative turbulent kinetic energy and positive exported wall pressure/temperature. These checks do not constitute complete thermodynamic admissibility, mesh independence or physical validation.

Frozen histories and verification records are retained in `verified_000050` through `verified_000300`. Each later checkpoint verifies earlier saved native/wall identities. Final base native and wall files match the numbered300 files byte-for-byte. The first three history records exactly match the pilot, all301 counters are consecutive and fixed CFL20 is verified throughout. Protected pilot and warm-reference hashes remain unchanged. Raw mesh copies are ignored; the pinned compressed mesh is retained.

Flow linear work ranges44-72 iterations per update, below cap80, with zero flow/SST/LM target misses. Recorded process wall time including import/output is1886.44 seconds, approximately31.44 minutes. The earlier warm study ran overlapping processes; no serial timing speedup is inferred from their wall-time ratio. Neither study reaches an accepted steady endpoint.

Four focused configuration/negative-input/archive tests pass. They cover the limited permitted configuration changes, rejection of warm/ambiguous initialization, absence of a native input, exact pilot replay, consecutive counters, saved-state hashes and lineage, final identities and explicit non-promotion. Both generated figures were visually inspected. Software/archive tests and inner-solver success do not imply aerodynamic accuracy.

## Decision for the project

This completes the planned initialization-sensitivity check. Freestream startup is feasible and its301-update trajectory differs from the warm trajectory, but neither satisfies the original convergence screen. Initialization alone is not demonstrated to resolve the blocker within this budget. No automatic further extension or change to the geometric baseline follows.

The unresolved prerequisite remains an accepted numerical convergence route for the reference airfoil. Before spending another long-run budget, document a specific source-supported numerical-recovery hypothesis, a bounded test and its acceptance criteria using these retained endpoints. A new method or model would need its own verification; agreement between two unconverged histories would not validate either. Physical-condition matching, mesh/domain sensitivity and experimental comparison remain required after numerical convergence. Actual-section polars, qualified DMS, unsteady wake/torque histories and selected rotor CFD remain downstream. Steady AC stays deferred.

## Reproduce the retained analysis

```powershell
python -m aero.e387_fresh_convergence analyze output/e387_fresh_convergence/20261118/continuous301
python -m unittest discover -s tests -p 'test_e387_fresh_convergence*.py' -v
python -m tools.plot_e387_fresh_convergence output/e387_fresh_convergence/20261118/continuous301
```

For a new execution, use `prepare <new-root>` then `run <new-root>` and `analyze <new-root>`. Preserve this archive and do not join a later restarted history to it as a continuous run.
