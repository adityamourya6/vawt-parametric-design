# Third E387 block: 3,003 main iterations, convergence still pending

Completed 1,001 more steady iterations from block 2. Global indices are
0-3002; raw local indices in block 3 remain 0-1000. Case options and mesh
are identical to block 2, with one thread and the same SST-LM physics.
Checkpoint identity and joined-history continuity were verified. The first
resumed Cl differs by only 4.109e-7, and Cd by -1.7885e-7.

![Joined history; dotted line marks the latest restart](sst_lm_block3/stitched_convergence.png)

## Unchanged convergence screen

Three nonoverlapping 100-iteration windows; force mean-change and final-window
span each below 0.1%. Density log10 RMS <= -13 and both transition log10 RMS
values <= -6 throughout the final window. These remain numerical screens,
not physical-validation guarantees.

| Check | Previous block | Third block | Outcome |
|---|---:|---:|---|
| Largest successive Cl mean change | 0.4837% | 0.1385% | Fails |
| Largest successive Cd mean change | 4.7952% | 2.3546% | Fails |
| Largest successive CMz mean change | 0.02821% | 0.07250% | Passes, including span |
| Worst final-window density log10 RMS | -10.2202 | -10.0579 | Fails |
| Worst final-window transition log10 RMS | -1.7783 | -2.6461 | Fails |

The mean residuals improved by 0.519, 0.296 and 0.865 log10 orders for density,
LM_1 and LM_2 respectively. Intermittent density-residual spikes mean the
worst-window density value is less favorable despite the improved mean.
No spikes were discarded. Force and transition trends continue to improve;
this block does not establish a complete stall or convergence.

Final-window diagnostic means: Cl=0.61595626, Cd=0.01445430,
CMz=0.08051081. They are **not qualified polar coefficients**. Lift's final
window span is also just above the limit (0.1061%); drag span is 2.0838%.
No criterion or numerical setting was relaxed to obtain a pass.

## Normalized far-field mass-flux diagnostic

Added an auxiliary one-update probe from the final checkpoint, exporting only
the closed Farfield boundary. It does not append a step to or alter the main
solution. The main history contains 3,003 updates; the probe is separate.

`aero/su2_mass_balance.py` integrates the exported nodal momentum over all
824 two-node boundary edges with trapezoidal edge quadrature. It checks a
connected closed ring and orients normals consistently outward. The metric is

```
edge_flux = 0.5 * (momentum_a + momentum_b) dot outward_normal_times_length
inflow = -sum(negative edge_flux)
outflow = sum(positive edge_flux)
relative imbalance = abs(outflow-inflow) / (0.5*(inflow+outflow))
```

Incoming and outgoing fluxes are 6.04342697 and 6.04342728 in the exported
momentum units. Their relative imbalance is **5.1084e-8**, or **0.0000051084%**.
The common nondimensional scale cancels in the ratio; the raw flux values are
not labelled kg/s. This is a small exported-field imbalance, not evidence of
eight-digit CFD accuracy: ASCII field precision and boundary quadrature apply.

The diagnostic resolves the earlier absence of a normalized boundary check.
It does not override force/transition failure or promote physical mass-balance
acceptance for a converged solution. The explicit acceptance flags remain false.
Synthetic tests verify uniform-flow closure, orientation/scale invariance,
nonzero imbalance detection and rejection of open/nonplanar/zero-flow inputs.

## Evidence and reproduction

The archive retains the new checkpoint, immutable input checkpoint, raw local
and joined global histories, exact case/mesh identities, force/residual checks
and inspected plot. The auxiliary probe records its source checkpoint hash,
one additional update, case, mesh and surface data. Git deduplicates identical
native checkpoint/mesh content referenced at multiple paths. Temporary volume
outputs and unrelated files are excluded.

```
python -m aero.continue_e387 PATH_TO_SU2_CFD PREVIOUS_RUN NEW_RUN
python -m aero.su2_continuation_report PREVIOUS_RUN NEW_RUN
python -m aero.probe_farfield PATH_TO_SU2_CFD NEW_RUN NEW_PROBE_FOLDER
```

Probe input templates and destinations must be new. The probe only accepts a
completed parent batch and uses separate restart input/output names.

All 139 project tests pass. Additional direct checks verify all 3,003 global
indices, unchanged case options, source checkpoint identity and probe lineage.
The benchmark remains unconverged. Physical reference agreement, mesh
independence, custom-section polars and CAD power evaluation remain gated.
Accepted CAD and the approved rotation policy are unchanged.

Next continue the saved state while checking the slower drag and transition
equations. If their mean trends plateau, run a controlled numerical sensitivity
experiment. A finer mesh is deferred until the baseline state settles.
