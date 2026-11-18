# Continuous E387 acoustic-CFL comparison

Completed 2026-11-18. This is a numerical convergence experiment on a two-dimensional reference airfoil, not a rotor simulation or a validated polar point.

## Decision

Both CFL2 and CFL20 complete the registered 301 uninterrupted updates, with zero flow/SST/LM inner-target misses and verified finite saved states. Both **fail** the unchanged force-stationarity, density-residual and transition-residual screen. Increasing CFL from 2 to 20 has not demonstrated convergence within this budget. No production setting, coefficient, polar, turbine ranking or optimization label is promoted.

This is a completed experiment with a negative convergence result. It does not establish that the problem can never converge, identify a root cause, or demonstrate physical unsteadiness.

## Controlled experiment

Both branches start from the same protected native state at completed lineage 1733 in `output/e387_flow_update_probe/20261118/matched3/limit02`. The first ten records exactly reproduce the corresponding bounded pilot. Each branch runs in one continuous solver invocation, with no intermediate restarts or joined histories. Final lineage is2034.

The paired configurations differ only in `CFL_NUMBER=2/20`. Mesh, executable, physical conditions, gradient/flux choices, low-Mach preconditioning, scalar time-step factor 1, flow update limit 0.2, linear cap 80 and tolerance 1e-6 remain unchanged. At fixed scalar factor, changing flow CFL also changes coupled scalar pseudo-time steps; this does not isolate momentum stepping alone. Both use the same output-only changes from the source: budget 301, output frequency 50 and retained native/wall files. Settings, inputs and source hashes are recorded in `experiment.json` and `analysis.json`.

The registered stop conditions are solver failure, five consecutive inner-target misses, malformed/nonfinite history, a failed peer, the301-update budget or a 5400-second operational timeout. Neither branch triggers a guard or timeout. Both exit with `batch_completed`.

## Unchanged acceptance and results

The final 300 records form three nonoverlapping 100-record windows: completed branch updates 2-101, 102-201 and 202-301. For each force coefficient, the final-window span and maximum successive window-mean change are normalized by the absolute final-window mean, with a 0.001 floor. **Both** measures must be below 0.1%. The worst final 100 density log10 RMS must be at most -13, and both transition log10 RMS values at most -6. Wall-field changes are supplementary observations, with no newly fitted threshold.

| Criterion | CFL2 | CFL20 | Required |
|---|---:|---:|---:|
| Completed uninterrupted updates |301|301|301|
| Flow/SST/LM inner-target misses |0/0/0|0/0/0|0/0/0|
| Final100 CL span |1.7606%|2.9851%|<0.1%|
| Final100 CD span |2.9969%|15.7252%|<0.1%|
| Final100 CMz span |1.5117%|0.9073%|<0.1%|
| Maximum successive CL window-mean change |1.9749%|10.6332%|<0.1%|
| Maximum successive CD window-mean change |3.4022%|31.7212%|<0.1%|
| Maximum successive CMz window-mean change |1.9926%|5.8251%|<0.1%|
| Worst final 100 density log10 RMS |-9.073218|-8.834124|<=-13|
| Worst final 100 transition log10 RMS |-2.120068|-2.168470|<=-6|
| Limited finite/integrity/inner checks |pass|pass|pass|
| Combined numerical convergence screen |FAIL|FAIL|pass|

The transition row is the larger residual across both LM variables and all final 100 records. Even if one variable reaches its target at the endpoint, that does not satisfy this gate.

Final100 diagnostic means CL/CD/CMz are 0.476470/0.132806/0.082439 at CFL2 and 0.587280/0.082002/0.089758 at CFL20. These are unconverged diagnostics, not accepted aerodynamic coefficients. The lower candidate drag is not a turbine performance improvement: the physical problem was held fixed and the numerical state is still evolving.

![Complete force and residual histories](histories.png)

## Saved wall evolution

The following are pointwise relative L2 changes between matched saved wall fields, not physical errors, residual norms or arc-length-weighted norms. Each interval spans 100 updates. All comparisons use 2354 matching wall points.

| Wall field | CFL2:101 to201 | CFL2:201 to301 | CFL20:101 to201 | CFL20:201 to301 |
|---|---:|---:|---:|---:|
| Pressure coefficient |1.5204%|1.5305%|11.9954%|7.0220%|
| Skin-friction coefficient |3.4692%|3.2951%|18.7353%|14.7278%|
| LM intermittency |3.0819%|2.9289%|15.6527%|11.2670%|

Several candidate changes decrease between these intervals, but remain substantial. Two interval observations cannot establish an asymptotic convergence rate or justify extrapolating the time needed to converge.

![Wall-field checkpoint changes](wall_changes.png)

## Work and integrity

Flow linear iterations per update range 35-37 at CFL2 and 46-53 at CFL20, below cap 80. Totals are 10,913 and 14,754 respectively. These counts measure linear iterations, not equivalent computational cost or convergence speed. Recorded process wall times including import/output are 1849.80 and 2445.86 seconds. The independent processes overlap, so their ratio does not establish serial speedup. Neither achieves an accepted converged endpoint.

Six native/wall checkpoint pairs per branch are retained at local indices 50/100/150/200/250/300, corresponding to completed branch updates 51/101/151/201/251/301 and lineage 1784/1834/1884/1934/1984/2034. All pass the limited finite/sign checks: finite native fields, positive density/energy/omega/transition-Re, nonnegative turbulent kinetic energy and positive exported wall pressure/temperature. These checks do not constitute a complete physical admissibility or accuracy proof.

Both final base native/wall files match their final numbered files byte-for-byte. Frozen prefix histories are in `verified_000050` through `verified_000300`; later verification confirms earlier saved native/wall identities remain unchanged. Protected source hashes and both ten-record pilot prefixes remain exact. Each case verifies fixed CFL throughout. Raw mesh copies are ignored by Git; compressed recoverable meshes are retained.

## Verification and reproduction

Five focused configuration/guard/archive tests pass. They check allowed configuration differences, rejection of ambiguous settings, paired-stop behavior, common protected starts, consecutive 301-record histories, pilot replay, checkpoint identities and lineage, and honest completion/non-promotion flags. Both generated figures were visually inspected. Software/archive tests do not imply aerodynamic validation.

To reproduce the analysis of the retained evidence:

```powershell
python -m aero.e387_acoustic_cfl_long analyze output/e387_acoustic_cfl_long/20261118/matched301
python -m unittest discover -s tests -p 'test_e387_acoustic_cfl_long*.py' -v
python -m tools.plot_e387_acoustic_cfl_long output/e387_acoustic_cfl_long/20261118/matched301
```

To rerun the experiment, use `prepare <new-root>`, then `run <new-root> cfl2` and `run <new-root> cfl20`; do not reuse or overwrite the archived root. Running both concurrently preserves the declared execution policy, but is not a serial timing benchmark.

## Consequence for the project

The experiment answers the bounded question: larger CFL is feasible here but has not delivered the required steady solution in 301 updates. Stop treating short-run feasibility or decreasing drag as qualification. Preserve this negative result before choosing a further solver experiment.

The next decision must address the reference convergence route: review the pinned official reference initialization and convergence strategy against this warm-start trajectory, and predeclare any new recovery experiment with a concrete hypothesis, budget, retained outputs and unchanged acceptance. Additional blind CFL increases or indefinite extensions are not justified by these results. A turbulence/transition-model change would be a different diagnostic problem, not validation of the current LM solution.

Even after numerical convergence, matched geometry/conditions, mesh/domain sensitivity and experimental comparison remain required. Only after credible actual-section polars are available can the project qualify DMS mean-power screening, then the 3D unsteady wake/torque-history route and selected rotor CFD. Steady AC remains deferred. No optimization training data are released by this experiment.
