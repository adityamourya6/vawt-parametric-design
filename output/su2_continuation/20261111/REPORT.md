# E387 steady continuation: improving, still unconverged

Completed another 1,001 iterations from the saved SST-LM state, for **2,002
steady updates total**. Raw local history remains index 0-1000; the joined
history uses global indices 0-2001, with the restart at global index 1001.
These are steady solver iterations, not physical time or turbine revolutions.

![Full joined force and residual history](sst_lm_block2/stitched_convergence.png)

## Restart and input integrity

The mesh hash and native input checkpoint match the prior run exactly.
The only changed config values are RESTART_SOL=YES and the separate input
solution basename. Mesh, physics, turbulence/transition assumptions, numerical
settings and one-thread execution are retained. The new restart_input.dat is
immutable; restart_flow.dat is a separate next checkpoint.

The first resumed Cl differs from the previous last Cl by only -5.5652e-6,
and Cd by -9.1188e-7. This confirms a continued solution rather than a cold
flow initialization. It does not prove bitwise equivalence to uninterrupted
iteration: pseudo-time/CFL and other initialization state may reset on restart.

## Same three-window convergence screen

The final three nonoverlapping 100-iteration windows are entirely inside this
new block. No sample crosses the restart boundary for the screening result.

| Check | Prior block | Continued block | Required |
|---|---:|---:|---:|
| Largest successive Cl mean change | 3.353% | 0.4837% | <0.1% |
| Largest successive Cd mean change | 12.421% | 4.7952% | <0.1% |
| Largest successive CMz mean change | 1.0094% | 0.02821% | <0.1% |
| Worst final-window density log10 RMS | -9.2445 | -10.2202 | <=-13 |
| Worst final-window transition log10 RMS | -0.9455 | -1.7783 | <=-6 |

Moment stationarity now passes both the mean-change and within-window-span
checks. Lift, drag and residual checks still fail. Final-window diagnostic
means are Cl=0.60431374, Cd=0.01909405 and CMz=0.07987537. They are not
qualified polar coefficients.

The mean final-window density residual decreased by about 0.98 log10 orders;
LM_1 by 0.184 and LM_2 by 0.822 relative to the preceding block. Together
with the smaller force drifts, this supports continued progress, not a clear
stall. No numerical-setting sensitivity run or tolerance relaxation was used
to turn that progress into a pass. The plot can look nearly flat while the
stricter quantitative force checks still fail.

## Qualification scope

The steady-history numerical target remains unmet. No physical reference,
finer-mesh or actual-section acceptance is promoted. Prior unconverged-state
y+ and mass-flow probes remain diagnostic; they are not reclassified by this
continuation. Accepted CAD and approved operating rotation are unchanged.

The implementation and output checks pass all 137 project tests. Tests verify
checkpoint/mesh identity, unchanged physics, first-force continuity, raw local
history preservation and the absence of duplicate or missing global indices.
Source hashes, input hashes and native checkpoint identities are archived.
The joined plot was inspected. Restart binaries are deliberately retained as
continuation inputs, rather than temporary solver files.

## Reproduction and next step

```
python -m aero.continue_e387 PATH_TO_SU2_CFD PREVIOUS_RUN_FOLDER NEW_RUN_FOLDER
python -m aero.su2_continuation_report PREVIOUS_RUN_FOLDER NEW_RUN_FOLDER
```

The default block is 1,001 iterations. The continuation loader automatically
uses the prior joined history if present and records the global offset. Output
destinations must be new. Single-thread startup qualification is preserved;
the histories do not claim uninterrupted internal numerical state.

Next continue from the new checkpoint under the same declared screen, watching
the slower drag and transition equations. If their improvement plateaus over
additional blocks, perform controlled numerical sensitivity rather than merely
adding iterations. Mesh refinement and custom-section CFD remain downstream
of a settled benchmark state.
