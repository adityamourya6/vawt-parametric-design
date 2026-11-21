# Polar routes vs measured NACA 0018 at low Reynolds number

Date: 2026-11-20. Preregistered in [PREREGISTRATION.md](PREREGISTRATION.md) (`da0e0df`, pushed before the run). Code: `aero/low_re_measured_check.py`. Data: `results.json`. Reference: Rogowski et al. 2025, CC BY 4.0, values stated in the text only.

![Clmax vs Re](clmax_vs_re.png)

| Re | Measured Clmax (α) | XFOIL-only | Hybrid, Sheldahl 0021 (primary) | Hybrid, Sheldahl 0015 |
| --- | --- | --- | --- | --- |
| 5e4 | **0.435 (3.0°)** | 0.916 (7.5°) | 0.883 (7.0°) | 0.883 (7.0°) |
| 8e4 | 0.803 (angle not stated) | 1.110 (12.5°) | 1.030 (9.0°) | 0.995 (8.0°) |
| 1e5 | 0.926 (12.04°) | 1.117 (11.5°) | 1.032 (9.0°) | 0.997 (8.0°) |
| 1.6e5 | 1.012 (14.02°) | 1.017 (9.5°)† | 1.017 (9.5°)† | 1.017 (9.5°)† |

† At Re 1.6e5, XFOIL's first local maximum sits at 9.5° (the preregistered definition). This is probably a separation-bubble kink rather than true stall, and every route inherits it.

## Verdict
| Route | L1 Clmax ≤ 0.15 | L2 angle ≤ 2° | Points failing | Consistent? | Closeness score (lower = closer) |
| --- | --- | --- | ---: | --- | ---: |
| XFOIL-only | pass at 1.6e5 only | pass at 1e5 only | 4 of 4 | **No** | 11.3 |
| Hybrid 0021 (primary) | pass at 1e5 and 1.6e5 | none | 4 of 4 | **No** | 11.0 |
| Hybrid 0015 | pass at 1e5 and 1.6e5 | none | 4 of 4 | **No** | 11.1 |

**No route is consistent with the measurements.** The routes are effectively tied on closeness. The hybrid routes match Clmax better at 1e5 and above, but stall 3–5° too early there.

Shared drag check (information): at Re 1.6e5, XFOIL's Cd at 0° is 0.0138 against a measured 0.0084, about 60% high. At Re 1e5, Cd near Clmax is 0.037 at 11.5° against a measured 0.029 at 12°.

## What this means
1. **Below Re ≈ 1e5, every route over-predicts lift**, by about 2× at Re 5e4. In that low-turbulence tunnel, NACA 0018 at Re 5e4 reaches only Clmax 0.435, at 3°.
2. **Even the hybrid route is optimistic there.** The hybrid already gave negative rotor Cp at 6 m/s, so this evidence does not make the current design look better. If anything, it makes it look worse.
3. The current design's blades run at about Re 4e4–9e4 at 6 m/s. That band is where the measured lift collapses. **This supports the earlier finding: the operating Reynolds number, not the solidity, is the main limit.**

## Limits
- **Turbulence:** the tunnel has turbulence intensity below 0.1%. A rotor blade sees wake and atmospheric turbulence, which usually triggers transition and delays this laminar collapse. So the measured values are likely a **pessimistic bound** for a rotor. The true rotor-blade behaviour probably lies between the measurement and XFOIL.
- **Section:** NACA 0018 is thicker than the designs' unwrapped sections (11–16%).
- **Scope:** this is static, 2D, increasing-α only, using values stated in the text. The large measured hysteresis and dynamic stall are not tested.
- No CAD, bounds or optimiser setting changed. This is section-polar evidence only, not rotor validation.

## Implication for the open decisions (user)
- No existing polar route can be called measured-qualified at Re ≤ 8e4. Any ranking at the current size and 6 m/s carries this uncertainty.
- The design levers that move the blades out of this regime are a larger rotor, a higher design wind or a longer chord. They remain the user's decision, held until SU2 reports.
