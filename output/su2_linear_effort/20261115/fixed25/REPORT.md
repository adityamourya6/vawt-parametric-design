# Coupled linear-solver effort at fixed CFL

## Experiment and verification

Two 101-update forks start from the same archived 5,004-update E387 restart with the pinned SU2 8.6.0 executable, mesh, physical inputs and one thread. Both use fixed CFL 25.393. The only difference between saved case options is LINEAR_SOLVER_ITER=5 versus 10. History now includes flow, turbulence and transition linear iterations/residuals plus CFL at every update. The wrapper accepts explicit history groups while preserving its existing default for older callers. Focused checks replay input hashes, pair options and the constant CFL.

## Result

| Quantity | Cap 5 | Cap 10 |
|---|---:|---:|
| Flow steps at global cap | 101/101 | 101/101 |
| Turbulence linear iterations | 3 | 3 |
| Transition linear iterations | 3 | 3 |
| Final flow linear log residual | -2.955650 | -5.450730 |
| Final density equation log RMS | -11.209608 | -11.210908 |
| Final intermittency equation log RMS | -5.659554 | -5.659554 |
| Final transition Reynolds equation log RMS | -3.634735 | -3.634735 |
| Final CL | 0.6127132112 | 0.6127115220 |
| Final CD | 0.01107507512 | 0.01107509563 |

The flow solve hits both tested caps without attaining its configured 1e-6 linear target. Earlier transition-only observations could not justify claiming the global cap was inactive. However, doubling this cap makes almost no change to the outer transition residual over the matched window (about 1.3e-7 log units at the endpoint). Consequently the flow cap is active but is not demonstrated as the cause or cure of the outer transition stall. Adaptive-CFL feedback was removed from this comparison.

## Next numerical question and limits

Use a sufficient linear cap to observe whether the flow solve reaches tolerance, then compare fixed CFL levels with all systems monitored. A fixed-step scalar update can be studied without the adaptive policy confounding which systems receive which pseudo-time step. Hold model/inflow/geometry fixed and do not treat a smaller residual after 101 updates as polar qualification. The present experiment is shorter than the existing three-window convergence screen; it establishes a numerical diagnosis, not convergence, measurement agreement or VAWT performance.
