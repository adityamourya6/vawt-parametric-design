# QBlade high-TSR tuning test: result

- **Rule:** `PREREGISTRATION.md`, fixed before the runs.
- **Data:** `results.json`, `cases/`, `run.log`.
- **Rotor:** Cheng's measured helical rotor, screen setting (2-point correction off).

## Verdict: no variant passes (as expected beforehand)

| Variant | Error at TSR 1.801 (measured 0.120) | Error at TSR 2.300 (measured 0.040) | Both periodic | Pass (both errors ≤ 0.04) |
| --- | --- | --- | --- | --- |
| base | +0.171 | +0.258 | no | no |
| GAMMAITERATIONS 500 | +0.171 | +0.258 | no | no |
| + GAMMARELAXATION 0.2 | +0.171 | +0.258 | no | no |
| panels 40 | +0.164 | +0.217 | no | no |
| vortex stretching on | +0.169 | +0.238 | yes | no |
| NEARWAKELENGTH 2 | +0.166 | +0.229 | no | no |
| FIRSTWAKEROW 0.5 | +0.168 | +0.208 | no | no |
| WAKERELAXATION 0.5 | +0.171 | +0.187 | no | no |

Stage 2 was not run, because no variant passed stage 1.

## Readings
- **With the screen setting, QBlade over-predicts at high TSR** by 0.16–0.17 at TSR 1.8 and 0.19–0.26 at TSR 2.3. With the curvature correction on, it under-predicts instead (−0.124 at TSR 1.8, `qblade_calibration`). Flow-curvature handling dominates the high-TSR error, and neither option is right.
- **The wake and solver settings move Cp by at most 0.07 at TSR 2.3 and 0.007 at TSR 1.8.** The error is 0.17–0.26, so these settings cannot close the gap. Together with the earlier finding that vortex-core settings change Cp by ≤ 0.001, the wake model is not the main cause.
- **The circulation-solver settings changed nothing, exactly.** On this rotor QBlade converges in at most 4 iterations, so the 100-iteration limit our own designs hit is not tested here.
- **Consequence:** the screen stays limited to TSR ≤ 1.5 (A2). Higher TSRs are checked with Fluent, not by retuning QBlade. The most likely cause, a lifting-line model applied to blades with c/R ≈ 0.75, is not tunable. This last point is an interpretation, not a measurement.
