# QBlade constant calibration on the Cheng helical rotor: result

- **Preregistration:** [PREREGISTRATION.md](PREREGISTRATION.md), commit `f8d1ce9`, pushed before any run.
- **Data:** `results.json`, `cases/*/result.json`.
- **Run time:** 2026-11-23 03:28 to 07:37 (4.1 h, measured), 60 QBlade cases, two at a time.

## Verdict: FAIL (all four preregistered gates)
No constant setting tested here makes QBlade match Cheng's measurement on the held-out tip speed ratios.

## Reproduction (step A)
The baseline at 5° reproduces the earlier route-S values to within 0.0001 at all three fit points (0.0315 / 0.0916 / −0.1238).

## What moved the fit (step B, 5°, fit RMS against measured; baseline 0.141)

| Constant | Best value | Fit RMS | Influence |
| --- | --- | --- | --- |
| `2PLIFTDRAG` (flow-curvature correction) | off | 0.106 | 0.035 |
| `TF_OYE` (dynamic-stall time constant) | 12 | 0.132 | 0.010 |
| `VORTEXVISCOSITY` | 2000 | 0.141 | 0.0007 |
| `WAKECORERADIUS` | 0.2 | 0.141 | 0.0003 |
| `BOUNDCORERADIUS` | 1.0 (baseline) | 0.141 | 0 |

- **The wake-core constants have essentially no effect** on Cp for this rotor (≤ 0.001).
- **Grid (step C):** `2PLIFTDRAG` × `TF_OYE`. Best: 2-point correction off with `TF_OYE` 6, fit RMS 0.093 at 5°.
- **Confirmation at 2.5° (step A2):** that setting stays best, with fit RMS 0.084 against 0.110 for the baseline.
  - The 5° → 2.5° change is ≤ 0.005 at TSR 0.9 and 1.25.
  - At TSR 1.8 it is 0.017–0.055, so the time step is still not converged there.

## Held-out test (step D, 2.5°, run once)

| TSR | Measured | Calibrated (2-pt off, `TF_OYE` 6) | Error | Baseline (unchanged settings) | Error |
| --- | --- | --- | --- | --- | --- |
| 1.14 | 0.065 | 0.108 | +0.043 | 0.083 | +0.018 |
| 1.46 | 0.105 | 0.205 | **+0.100** | 0.102 | **−0.003** |
| 2.30 | 0.040 | 0.238 (not periodic) | +0.198 | −0.497 | −0.536 |

Gate results:
- **G1 (periodic): fail.** TSR 2.30 is not periodic.
- **G2 (held-out RMS ≤ 0.03): fail.** The RMS is undefined because of the non-periodic point; the errors themselves are 0.04–0.20.
- **G3 (each held-out point within 0.05): fail.**
- **G4 (no overfitting): fail.**
- **Baseline held-out RMS:** 0.310.

## Reading
- **The calibration trades accuracy where we need it for accuracy where we don't.**
  - Switching the flow-curvature correction off removes the collapse above TSR 1.6.
  - But it over-predicts by 0.04–0.10 at TSR 1.14–1.46.
- **Observation, outside the preregistered test (post hoc):** the **unchanged baseline** is within 0.02 of the measurement at the three points nearest our designs' operating range (TSR 1.14, 1.25, 1.46).
  - At 2.5°, held out: +0.018 at 1.14 and −0.003 at 1.46.
  - At 5°: +0.002 at 1.25.
  - It fails only above about TSR 1.6.
  - This is 3 points on one rotor, and it was noticed after the fact. It is evidence, not validation.
- **No constant in QBlade fixes both regimes.** This is consistent with the earlier diagnostics (`cheng_helical/diagnostics/REPORT.md`).

## Consequence
- **No calibrated QBlade.** The baseline settings stay in use.
- **QBlade output for our designs is restricted to TSR ≤ 1.5.** That is where it tracked Cheng (post-hoc observation, not a passed gate). This limit is to be confirmed by the user before the 64-design screen.

## Limits
- One rotor, digitised from a figure, with no stated uncertainty.
- Convergence is only shown from 5° to 2.5°.
- The polar Reynolds-number route was not tested (deferred).
