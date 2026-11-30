# Wind-speed sensitivity of the corrected 3D QBlade helical model

Date: 2026-11-20. Scope: [SCOPE.md](SCOPE.md), information only with no gate. Code: `aero/helical_wind_sweep.py`. Data: `results.json`.

![Cp vs wind](cp_vs_wind.png)

| Polar route | Wind (m/s) | TSR 1.0 | TSR 1.5 | TSR 2.0 |
| --- | ---: | ---: | ---: | ---: |
| Hybrid (XFOIL attached + Sheldahl stall) | 4 | −0.310 | −0.513* | −1.647 |
| | 6 | −0.265* | −0.710* | −1.679 |
| | 8 | −0.220* | −0.686 | −1.591 |
| | 10 | −0.204 | −0.652 | −1.420 |
| XFOIL-only unwrapped (stall delayed, optimistic) | 4 | +0.013 | −0.022 | −0.259 |
| | 6 | +0.044 | +0.008 | −0.191 |
| | 8 | +0.043 | +0.026 | −0.140 |
| | 10 | +0.050 | +0.044 | −0.098 |

\* The circulation solver reached its 100-iteration cap. Every point is periodic (≤ 0.01).

## Findings
1. **Wind speed (Reynolds number) matters, but less than the polar choice.** From 4 to 10 m/s, Cp improves by 0.04–0.25 within each route. The gap between routes is 0.3–1.5.
2. **Even the optimistic polar gives at most Cp ≈ +0.05** for the 3D helical rotor, at TSR 1.0–1.5, across the whole approved 4–10 m/s range. The realistic-stall polar gives negative power everywhere.
3. **Power falls steeply with TSR above 1** on both routes, so the peak, if any, may be **below TSR 1**, which was not tested. That is typical of very high-solidity rotors: here σ = Nc/(2R) ≈ 3·0.10/(2·0.134) ≈ 1.1, whereas common Darrieus designs use about 0.1–0.4.
4. 2D mid-height sections were more favourable (unwrapped +0.13 at 6 m/s, TSR 1.5). The 3D model adds tip losses and the helical sweep, which lower Cp further.

## Interpretation (not validated performance)
- Within the approved size and operating range, **this QBlade model predicts the current helical family produces little or no net power**: blade-only, so before strut and shaft losses.
- The dominant reason appears to be **very high solidity at low Reynolds number**, not the wind speed.
- QBlade itself is unqualified at c/R ≈ 0.8, so this is a model prediction. The SU2 ordering reference and its Reynolds-robustness check will add independent 2D evidence.

## Suggested next steps
1. **Cheap:** extend the same model to TSR 0.5 and 0.75 at 6 m/s, both routes, to find where (or whether) the power peak lies.
2. **Design decision (user):** consider widening the design space toward lower solidity (a larger guide radius relative to chord, a smaller chord scale, or 2 blades), where small Darrieus rotors are known to work better. This changes approved bounds and so needs your approval.

## Addendum: low TSR at 6 m/s (`results_with_low_tsr.json`, `cp_vs_tsr_6ms.png`)
| TSR | 0.5 | 0.75 | 1.0 | 1.5 | 2.0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hybrid | −0.070* | −0.155* | −0.265* | −0.710* | −1.679 |
| XFOIL-only | 0.000 | +0.004 | +0.044 | +0.008 | −0.191 |

\* The circulation solver reached its iteration cap. At TSR 0.5 the blade Reynolds number (about 2e4) is below the lowest table (3e4), so QBlade clamps to it. The TSR 0.75 case folders are named `tsr0.8` because of one-decimal formatting; the inputs used TSR 0.75.

**Conclusion:** there is no hidden peak at low TSR. In this model the current helical family's best is Cp ≈ 0.04 (optimistic polar) to negative (realistic polar). Within the approved bounds, the outcome is limited mainly by very high solidity at low Reynolds number. That makes the lower-solidity design-space question the main open decision.

## Correction (2026-11-20, after the lower-solidity what-if)
The lower-solidity what-if ([../solidity_whatif/REPORT.md](../solidity_whatif/REPORT.md)) found Cp at most about +0.05 even at σ ≈ 0.35. The statements above that solidity "appears to be" the dominant limitation are therefore **not supported**. In this model the main limit is low-Reynolds section drag and stall. Solidity is secondary.
