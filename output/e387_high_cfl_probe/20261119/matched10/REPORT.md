# Common-start CFL20/200 headroom check

Completed 2026-11-19. **Both branches pass the registered ten-update numerical-feasibility check.** The CFL20 control exactly reproduces its prior cap80 history despite the new common cap200. The CFL200 branch meets every inner target with82-87 flow linear iterations per update. This permits consideration of a further bounded convergence experiment; it does not demonstrate convergence, a speedup to convergence, a root cause or aerodynamic accuracy.

## Mechanism and scope

The fixed-state local pseudo-time candidates in tagged SU2 v8.6.0 are:

`dt_conv = CFL * V / Lambda_inv`

`dt_visc = CFL * 0.25 * V^2 / Lambda_visc`

The selected step is their minimum, subject to the maximum-step cap. Before caps, both candidates scale with CFL. The implicit assembly uses `Delta=V/dt` in its pseudo-time diagonal; with low-Mach preconditioning active this is a block contribution. Raising CFL can therefore reduce pseudo-time diagonal dominance and permit larger nonlinear updates while making the linear system harder. It is a numerical mechanism, not a guarantee of faster residual decay.

The earlier full spectral reconstruction at saved lineage1733 identified acoustic/convective selection, not a proven convergence cause or a classification of the present fresh301 state. This experiment directly checks initial recorded time-step extrema at the present common start. Adaptive-CFL registration was reviewed, but adaptation remains disabled so one fixed-CFL change can be isolated. CFL200 is a preregistered decade increase, not a claim that this is a universally recommended setting.

## Controlled setup

Both serial one-thread branches read the same protected native input from:

`output/e387_fresh_convergence/20261118/continuous301/run/restart_flow.dat`

This is the unconverged fresh lineage301 state. Each new endpoint is lineage311 after ten updates. The final paired configurations differ only in `CFL_NUMBER=20/200`. Both use FGMRES, LU-SGS, scalar factor1, flow update limit0.2, the same mesh/flux/SST-LM/physical conditions and a common linear cap200. The cap is raised from80 for both branches; the target remains1e-6. Higher allowed work is not a looser target.

Each case is bounded by ten updates,600 seconds and the unchanged five-consecutive-inner-miss/nonfinite/malformed history guard. Any individual inner miss fails feasibility even if it does not trigger the five-miss guard. Neither branch hits a guard or timeout. The larger flow CFL also changes coupled scalar stepping at fixed factor1; this is not a momentum-only or physical-time experiment.

The initial host inventory found no SU2 worker and approximately11.2GiB free memory. Tagged FGMRES source grows its basis with the iteration limit and accepts m<=1000. The recorded4.21GiB basis-array estimate for cap200 across4+2+2 variables is a planning estimate, not a measured peak. Cases run serially. No production hardware requirement is inferred.

## Acceptance and recorded results

| Registered observation/check | CFL20 control | CFL200 candidate |
|---|---:|---:|
| Completed finite consecutive records |10|10|
| Flow/SST/LM inner-target misses |0/0/0|0/0/0|
| Flow linear iterations/update |49|82-87|
| Common linear cap |200|200|
| Limited native/wall finite/sign endpoint |pass|pass|
| Base native/wall equal numbered endpoint |yes/yes|yes/yes|
| Ending lineage |311|311|
| Recorded process wall seconds, including import/output |114.0860|197.4245|
| Registered short feasibility |pass|pass|

The control's complete ten-record history exactly matches the previously archived cap80 LU-SGS case. Thus the shared cap increase does not change this recorded control trajectory. That result does not establish cap independence at every state or CFL.

The first recorded Min DT candidate/control ratio is10.000000000000002 and Max DT ratio10.0, meeting the preregistered1e-8 relative tolerance around10. This verifies the expected initial extrema scaling at the shared state. It is not an export of every node's time step or evidence of equal physical time later in the evolving trajectories.

All native fields are finite; endpoints meet the limited positive density/energy/omega/transition-Re, nonnegative turbulent kinetic energy and positive exported wall pressure/temperature checks. These are not complete thermodynamic-admissibility or physical-accuracy checks. Native inputs match the protected source, final base native/wall files match local numbered index9 and source/prior-control hashes remain unchanged.

The candidate's observed82-87 flow iterations exceed the old80-iteration budget and leave headroom below the new200 cap. This explains why the larger common budget is relevant to this test; it does not guarantee sufficient headroom throughout a longer run.

## Evolution is not qualification

| Final-five diagnostic mean | CFL20 | CFL200 |
|---|---:|---:|
| CL |0.5609413|0.5795618|
| CD |0.0979498|0.0860098|
| Density log10 RMS |-9.004877|-8.504987|
| LM intermittency log10 RMS |-5.902998|-5.737983|
| LM transition-Re log10 RMS |-2.257984|-1.534074|

CFL200 produces larger force/field evolution over ten updates while its final-five density and transition residual means are higher during this transient. Smaller CD is not an optimization gain or evidence of movement toward the correct steady solution. No favorable trend was used as a fitted feasibility criterion.

![Complete recorded force and residual histories](histories.png)

![Recorded linear effort and bounded-run times](effort.png)

Paired ending wall Cp/Cf/intermittency pointwise relative L2 differences are8.164/14.932/11.936%. These compare different numerical trajectories at equal update counts, not physical errors or a consistency gate requiring two different CFLs to produce the same transient. One serial pair cannot establish a reliable runtime comparison; neither branch reaches an accepted converged endpoint.

## Decision and next experiment

The short candidate is numerically feasible at the larger common solve budget. No production setting, coefficient, polar or optimization label is promoted. Ten records cannot satisfy the unchanged original three100-window force/density/transition convergence screen, and a cause or convergence-speedup remains unproved.

If proceeding, predeclare a continuous CFL200 study from the same301 source, requiring exact ten-record pilot replay, retained late native/wall snapshots, zero inner-target misses and the original three-window acceptance. Start again from the shared source rather than append this short endpoint when claiming a continuous study. A single longer candidate can test stationarity; claiming comparative time to convergence would require suitable matched control evidence.

Budget the next study explicitly: extrapolating this short197.4-second batch to301 updates suggests roughly99 minutes, but that is an operational estimate rather than a predicted convergence time. Solver effort and host load may change. Do not start an indefinite extension or infer a repeatable acceleration from the tenfold initial step alone. Physical matching, mesh/domain sensitivity and measurement comparison remain downstream of numerical convergence. Actual-section polars, qualified DMS, unsteady wake/torque histories and selected rotor CFD remain unreleased; AC stays deferred.

## Verification and sources

Four focused configuration/archive tests pass, covering common cap/unchanged tolerance, the sole paired CFL change, rejected unregistered/ambiguous settings, common input/control replay, endpoint provenance and honest feasibility/non-promotion. Both figures were visually inspected. Three tagged source files and line-numbered excerpts are archived in `tagged_sources.json`; this correspondence is not an independently verified executable build.

```powershell
python -m aero.e387_high_cfl_probe analyze output/e387_high_cfl_probe/20261119/matched10
python -m unittest discover -s tests -p 'test_e387_high_cfl_probe*.py' -v
python -m tools.plot_e387_high_cfl_probe output/e387_high_cfl_probe/20261119/matched10
```

Prepare a new root for a rerun; preserve this archive. Tagged primary sources: [local-step and implicit assembly](https://github.com/su2code/SU2/blob/v8.6.0/SU2_CFD/include/solvers/CFVMFlowSolverBase.hpp#L553), [FGMRES basis and dispatch](https://github.com/su2code/SU2/blob/v8.6.0/Common/src/linear_algebra/CSysSolve.cpp#L421), and [adaptive-CFL option registration](https://github.com/su2code/SU2/blob/v8.6.0/Common/src/CConfig.cpp#L1931). Current [official linear-solver guidance](https://su2code.github.io/docs_v7/Linear-Solvers-and-Preconditioners/) is context, not a substitute for the pinned source or experimental evidence.
