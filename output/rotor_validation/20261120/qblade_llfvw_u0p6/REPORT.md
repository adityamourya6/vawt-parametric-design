# QBlade free-vortex wake on UNH-RVAT at 0.6 m/s: preregistered lower-Re check

Date: 2026-11-20. Branch: `experiment/rotor-evaluator-validation`.

- Preregistration: [PREREGISTRATION.md](PREREGISTRATION.md), committed and pushed as `bef3305` before any 0.6 m/s run.
- Reproduce: `python -m aero.rvat_qblade campaign_u06`, about 20 minutes. Gates recompute from the archived histories with `evaluate_u06()`.

## Verdict: PASS (all preregistered gates, no amendment)

| Gate | Value | Result |
| --- | --- | --- |
| G1: all 8 runs complete; every 3-revolution window change ≤ 0.01 | max 0.0037 | pass |
| G1: 2.5° step at TSR 1.9 changes Cp ≤ 0.02 | 0.2791 → 0.2772 | pass |
| G2: peak within ±0.3 of measured TSR 2.0 | 1.9 | pass |
| G3: peak Cp in [0.22, 0.38] | 0.279 | pass |
| G4: TSR 1.0 and 2.8 at least 0.08 below peak | 0.043 and 0.144 vs 0.279 | pass |
| G5: peak below the 1.0 m/s 24-revolution peak (0.308) | 0.279 < 0.308 | pass |

![comparison](comparison.png)

## Point comparison (measured whole rotor vs blade-only model)

| TSR | Measured Cp (± expanded unc.) | LLFVW + OYE, 24 rev | Model − measured |
| ---: | ---: | ---: | ---: |
| 1.0 | 0.051 ± 0.007 | 0.043 | −0.008 |
| 1.3 | 0.151 ± 0.009 | 0.108 | −0.043 |
| 1.6 | 0.202 ± 0.010 | 0.165 | −0.037 |
| 1.9 | 0.232 ± 0.013 | 0.279 | +0.047 |
| 2.2 | 0.206 ± 0.016 | 0.260 | +0.054 |
| 2.5 | 0.143 ± 0.018 | 0.202 | +0.059 |
| 2.8 | 0.058 ± 0.019 | 0.144 | +0.086 |

## Interpretation

- **Error pattern:** the same as at 1.0 m/s. The model reads low below the peak by about 0.04 and high above it by +0.05 to +0.09. The high side has the sign expected from the omitted strut and shaft drag. The low side is not explained by missing losses.
- **Peak height:** predicted peak Cp falls by 0.029 from 1.0 to 0.6 m/s, against a measured fall of 0.025. The model's only Reynolds dependence is the polar interpolation. It captures this trend direction and roughly its size; both runs use the same protocol.
- **Combined with the 1.0 m/s test:** the QBlade LLFVW + OYE route is **provisionally adequate for straight high-solidity rotors (Nc/R = 0.84) across Re_c ≈ 1.7e5 to 2.8e5**. It locates the peak TSR and predicts peak Cp with a consistent positive bias of about +0.04 to +0.05.

## Scope

- One rotor, in water, with no blockage correction.
- NACA 0021 polar standing in for 0020 blades; blade-only model.
- QBlade default wake and OYE parameters.
- The helical CAD rotor is not validated: different blade shape, about twice the solidity, lower Reynolds number, and recovered profiles without qualified polars.
- The route has a consistent bias, which is acceptable for ranking. It is not an absolute power prediction.

## Next

Check whether the helical rotor runs stably in QBlade at its actual solidity and Reynolds number, using a declared surrogate polar. In parallel, decide the polar route for the recovered profiles: XFOIL in the attached range plus a documented 360° extrapolation, or a NACA 00XX surrogate. Then check whether that choice changes design ranking.
