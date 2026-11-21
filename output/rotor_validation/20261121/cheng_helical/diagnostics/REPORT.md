# Diagnostics: one-factor QBlade sensitivity on the helical benchmark (labelled, outside the preregistered test)

Scope: [SCOPE.md](SCOPE.md). Route X polar, helical rotor, 24 revolutions, AMD iGPU. Data: `results.json`.

| Factor changed from baseline | Tip speed ratio 1.14: Cp (change) | 2.30: Cp (change) |
| --- | --- | --- |
| Baseline (OYE dynamic stall, 2-point correction on, 5° step, 20 panels) | 0.314 | −0.399 (not periodic) |
| Measured | 0.065 | 0.040 |
| 2-point flow-curvature correction off | 0.411 (+0.096) | 0.158 (+0.557, not periodic) |
| Dynamic stall off | **0.065 (−0.249)** | −0.779 (−0.380) |
| Time step 2.5° | 0.336 (+0.022) | −0.598 (−0.199, not periodic) |
| 40 panels | 0.292 (−0.023) | −0.391 (+0.008) |

"Dominant" (change > half the gap to the measurement, a post-hoc diagnostic threshold): dynamic stall at both tip speed ratios; the 2-point correction at 2.30.

## Reading
- **Slow speed:** the OYE dynamic stall model adds about 0.25 of power. Switching it off matches the measurement at 1.14, but that is a single point, and turning dynamic stall off is physically questionable.
- **Fast speed:** the 2-point flow-curvature correction drives the collapse. Switching it off gives +0.16, but the run does not settle.
- **No single switch fixes both speeds.** Dynamic stall off makes the fast-speed point worse.
- **Panel count is converged** (±0.02). The **time step is not converged at the fast speed** (0.2 change, not periodic). Fast-speed results at 5° should therefore be treated as unconverged.
- These findings motivated the configuration sweep preregistered in `../../evaluator_day/PREREGISTRATION.md` (`561f066`), which tests the combinations under blind cross-validation.
