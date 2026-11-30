# QBlade polar routes vs a measured helical rotor at chord Re 6e4: result

Date: 2026-11-21. Preregistration: [PREREGISTRATION.md](PREREGISTRATION.md) (`4a8d935`, pushed before any run). Code: `aero/cheng_benchmark.py`. Data: `results.json`. Reference: Cheng et al. 2017 / Heo et al. 2016 (CC BY), values read from the figure's vector data.

![Cp vs measured](cp_vs_measured.png)

| TSR | 0.90 | 1.14 | 1.25 | 1.46 | 1.80 | 2.30 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Measured** | 0.010 | 0.065 | 0.090 | 0.105 | **0.120** | 0.040 |
| X: XFOIL-only | 0.197 | 0.314 | 0.317 | 0.301 | 0.057 | −0.399 (NP) |
| H: hybrid (Sheldahl stall) | 0.125 | 0.234 | 0.234 | 0.194 | −0.106 (NP) | −0.711 (NP) |
| S: Sheldahl NACA 0018 tables | 0.032 | 0.079 | 0.092 | 0.090 | −0.124 | −0.630 |

NP = not periodic (window change > 0.01).

## Verdict: **all three routes fail** (preregistered gates)
| Route | B0 periodic | B1 peak TSR (model) | B2 peak level | B3 RMS | Pass |
| --- | --- | --- | --- | --- | --- |
| X | fail | fail (1.25) | fail (0.317) | fail (0.253) | **No** |
| H | fail | fail (1.14) | fail (0.234) | fail (0.338) | **No** |
| S | pass | fail (1.25) | pass (0.092) | fail (0.291) | **No** |

## Findings
1. **Every route collapses above TSR about 1.5.** Measured Cp keeps rising to 0.12 at TSR 1.8, but all three routes drop steeply to strongly negative values by TSR 2.3. Since the drop happens whichever polar is used, **it is a model-level problem in this regime (helical, Nc/2R ≈ 1, Re ≈ 6e4), not mainly a polar problem.** SU2 showed the same pattern at c/R 0.8, with QBlade falling off with TSR much faster than CFD.
2. **Below TSR 1.5, the polar matters and route S fits well.** The Sheldahl tables give 0.032 / 0.079 / 0.092 / 0.090 against a measured 0.010 / 0.065 / 0.090 / 0.105. The XFOIL and hybrid routes over-predict by 0.1–0.25 there.
3. **The project's "realistic" hybrid route is not reliably pessimistic.** It over-predicts at low TSR and under-predicts at higher TSR. Its negative Cp for our design is therefore **not evidence** that the design produces no power (assumption register item R3 is confirmed as contradicted).
4. **Consequence:** the QBlade evaluator, as configured, is **not qualified** for helical rotors with Nc/2R ≈ 1 at Re ≈ 6e4, the regime of our design. Every what-if conclusion stays provisional.

## Limits
- One rotor.
- Values read from a figure; the paper states no experimental uncertainty or blockage correction.
- "Chord Re" was interpreted as U·c/ν.
- The measurement includes support and generator losses, while QBlade is blade-only.

None of these can explain the model's sign change at TSR 2.3.

## Next (fixed before seeing the diagnostics or the second benchmark)
- The second benchmark (straight H-rotor, `../weber_hdarrieus/`) shows whether the high-TSR collapse also occurs without the helix.
- The one-factor diagnostics (`diagnostics/`) show whether a QBlade setting drives the collapse. Any candidate fix needs a new preregistered test on **both** benchmarks.
- If neither resolves it, the Fluent route (`plans/FLUENT_VALIDATION_DRAFT.md`) becomes Phase 1, step 3.
