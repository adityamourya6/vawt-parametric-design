# Continuous matched-start CFL comparison

Date: 2026-11-18. Two 301-update branches from the identical protected E387 state 1409. Only paired CFL_NUMBER differs (2 versus 5). Each branch is continuous, one-thread, with fixed scalar ratio 1, cap 80, tolerance 1e-6 and the existing automatic guard. Physics, mesh, gradient scheme and low-Mach preconditioning are unchanged. This is a numerical experiment on the reference airfoil, not the turbine rotor.

## Completion and provenance

Both branches complete with 301 finite consecutive history records, zero flow/SST/LM inner-target misses and finite native/wall snapshots passing the limited sign checks. Local snapshot indices 100/200/300 correspond to completed updates 101/201/301 and lineage 1510/1610/1710. Final base and numbered native/wall endpoints match by hash. Original protected source files remain unchanged.

The interrupted attempt remains preserved under the 20261117 directory, with unknown cause and no claim of solver failure. Recovery reproduces every available interrupted record exactly (80 for CFL 2; 64 for CFL 5), as well as both 20-update pilot histories. No interim restarts occur in either completed recovery branch.

## Original history screen

The unchanged screen uses the last 300 records as three nonoverlapping 100-record windows. It requires force span and successive-window mean drift below 0.1%, worst final-window density log10 RMS <= -13, and worst transition log10 RMS <= -6. These are this project numerical criteria, not universal physical-error bounds.

| Quantity | CFL 2 | CFL 5 | Requirement |
|---|---:|---:|---:|
| Final-window lift span | 2.5340% | 4.3394% | < 0.1% |
| Final-window drag span | 3.4957% | 7.3089% | < 0.1% |
| Final-window moment span | 3.2170% | 3.6556% | < 0.1% |
| Worst final-window density log10 RMS | -9.061846 | -9.035726 | <= -13 |
| Worst final-window transition log10 RMS | -1.978453 | -2.084550 | <= -6 |

All three forces also fail the successive-window mean-drift condition. Both branches therefore fail the full declared history screen. The history traces remain evolving; neither result establishes a converged aerodynamic coefficient.

## Direct late wall evolution

| Relative L2 change between updates 201 and 301 | CFL 2 | CFL 5 |
|---|---:|---:|
| Pressure coefficient | 1.8500% | 3.9390% |
| Skin-friction vector | 3.9380% | 7.8414% |
| Intermittency | 3.4848% | 6.9876% |

These are differences between saved states, not errors versus truth. No new wall-field acceptance threshold is fitted. Continued wall evolution is measured directly late in each run, so it cannot be dismissed as an inference from the initial restart alone.

## Numerical effort and decision

Flow linear iterations range from 32 to 35 (total 10089) at CFL 2 and 39 to 45 (total 12961) at CFL 5. Measured wall times, including import/output, are 2355.35 and 2883.35 seconds. The two processes overlap on the same machine; these timings do not establish serial speedup or time-to-convergence. Iteration counts are numerical-effort observations.

CFL 5 produces greater state/force evolution per fixed update budget and somewhat lower transition residual levels, but neither case is stationary or meets the density/transition screen. Lower drag, larger changes, or movement toward an experimental value is not sufficient to select a setting. No candidate, coefficient, section polar, DMS label or optimization ranking is promoted. This bounded test does not identify a physical or numerical root cause, or prove that a steady solution is impossible.

Next apply the prepared read-only regional comparison to the final two native snapshots, then use that evidence to target a spatial residual/conditioning diagnostic. A further long continuation is not justified merely by larger pseudo-steps. Mesh/domain/inflow and experimental validation remain downstream even after numerical convergence.

## Reproduction and verification

The registered experiment.json pins source, binary, mesh, pilot and interrupted-evidence identities. The archived compressed mesh regenerates ignored decompressed copies. Use python -m aero.e387_warm_cfl_long analyze <root> to repeat the assessment; preparation and run commands are in that module. Four configuration/provenance/archive tests pass. Both full-history and late-wall figures were visually inspected for labels, trends and scope. Software checks and finite/sign diagnostics do not establish physical accuracy.

The first101 and second201 directories preserve frozen intermediate histories and verification manifests, committed while the simulations continued. All final data are retained in the branch folders; comparison.json records explicit non-promotion flags.
