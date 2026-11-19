# Three-update freestream/warm initialization check

Completed 2026-11-18. Both cases pass the registered **short numerical feasibility** checks. Neither is a converged or physically validated airfoil solution.

## Experiment

The preceding initialization audit found no broken native-input ancestry or missing preliminary solve required by the supplied reference. This check asks whether current CFL20/cap80 settings can also start directly from freestream, before considering a longer experiment on initial-state dependence.

Each case runs three uninterrupted updates on the same175,775-node mesh, with the same executable, physical inputs, numerical methods, fixed CFL20, scalar factor1, flow update limit0.2, linear tolerance1e-6 and cap80. The warm case reads the protected2034 endpoint of the prior continuous CFL20 study. The fresh case has `RESTART_SOL=NO` and no native restart input. The final paired configurations differ **only** in `RESTART_SOL`. Both use identical three-update and output-frequency1 changes from the source. All source hashes and bounds were recorded in `experiment.json` before execution.

Both cases have the existing nonfinite/malformed/five-consecutive-inner-miss guard and a300-second operational bound. Three updates cannot trigger a five-miss streak, so any single recorded miss separately fails feasibility. Both finish normally; no guard or timeout triggers.

## Results

| Check | Fresh freestream | Warm2034 |
|---|---:|---:|
| Completed consecutive updates |3|3|
| Flow linear iterations/update |71-72|53|
| Flow/SST/LM target misses |0/0/0|0/0/0|
| Limited native/wall finite/sign checks |pass|pass|
| Base native/wall equal final numbered files |yes/yes|yes/yes|
| Ending lineage update count |3|2037|
| Registered short numerical feasibility |pass|pass|
| Original three100-window convergence screen |insufficient history|insufficient history|
| Qualified coefficients / optimization labels |none|none|

The native endpoint and wall files are saved at local index2, corresponding to three completed updates. The sign checks cover positive density/energy/omega/transition-Re, nonnegative turbulent kinetic energy and positive wall pressure/temperature; native fields are finite. These limited checks do not prove full thermodynamic admissibility or physical accuracy. The warm input hash exactly matches the protected source, whose configuration, state, history, metadata and compressed mesh remain unchanged.

The fresh startup has large force transients: its recorded CL moves from30.9234 to2.02136 and CD from15.1262 to1.82982 over these three updates. Those are startup diagnostics, not aerodynamic predictions. The warm endpoint is also unconverged, as established by the prior301-update study. A smaller warm force transient is expected from its different starting state and does not prove it is more accurate.

## Decision

The fresh route is numerically feasible over three updates at the current settings, with less linear headroom than the warm case. This removes an immediate startup failure as an obstacle to a bounded fresh-start test. It does not establish that a longer run stays finite, meets inner targets, converges, converges faster, removes initial-state dependence or agrees with measurements. Do not extrapolate a convergence time from three records or compare time-to-convergence between these different starting states.

The next justified experiment is one **continuous301-update fresh-start run**, using these same physical/numerical settings and replaying the first three startup records exactly. Start again from freestream rather than appending this three-update endpoint, so the full study has an uninterrupted history. Retain numbered native/wall checkpoints, the existing guard and original three100-window force/density/transition acceptance. Declare the operational limit before running. Preserve any failure. Compare with the already archived warm301 trajectory only as initial-state sensitivity at fixed settings, not as a common-state speed benchmark or an independent accuracy reference. No further automatic extension follows from feasibility alone.

The existing actual-section polar/DMS/unsteady-wake/selected-CFD release sequence remains unchanged, and AC remains deferred. No production setting or aerodynamic label is promoted by this check.

## Verification and retained evidence

Five initialization-related tests pass: three from the source/lineage audit and two for this probe. The new checks cover the permitted paired configuration difference and rejected duplicate options; archived initial-state identity, endpoint integrity, conditional feasibility decisions and explicit non-promotion. Histories, run metadata, configurations, compressed meshes, native/wall endpoints, force breakdowns and analysis are retained. No figures are needed to assess this three-record feasibility result.

Reproduce analysis with:

```powershell
python -m aero.e387_initialization_probe analyze output/e387_initialization_probe/20261118/fresh_warm3
python -m unittest discover -s tests -p 'test_e387_initialization*.py' -v
```

For a rerun, use `prepare <new-root>`, `run <new-root>` and `analyze <new-root>`. Do not overwrite this archive. Raw meshes are ignored; identical compressed copies are retained.
