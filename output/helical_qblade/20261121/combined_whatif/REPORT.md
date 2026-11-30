# What-if: larger rotor combined with lower solidity (information study, PROVISIONAL)

Date: 2026-11-21. Scope: [SCOPE.md](SCOPE.md), written and pushed before the runs, no gate. Code: `aero/combined_whatif.py`. Data: `results.json`.
- 24 runs on the RTX 3060. All are periodic, and none reached the circulation cap.
- ^ marks blade Re above 2e5, where the polars are clamped to the 2e5 data.

![Cp combined](cp_combined.png)

| Route | Variant (c/R, N), chord ×2 | σ | TSR 2.0 | 2.5 | 3.0 | 3.5 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Hybrid | 0.35, 3 | 0.53 | −0.575 | −0.979 | −1.168^ | −1.210^ |
| | 0.35, 2 | 0.35 | −0.377 | −0.688 | −0.923^ | −0.952^ |
| | 0.25, 3 | 0.38 | −0.416 | −0.760 | −1.026^ | −1.057^ |
| XFOIL-only | 0.35, 3 | 0.53 | +0.051 | −0.014 | −0.144^ | −0.318^ |
| | 0.35, 2 | 0.35 | +0.066 | +0.014 | −0.037^ | −0.140^ |
| | 0.25, 3 | 0.38 | +0.057 | +0.000 | −0.059^ | −0.166^ |

## Findings (model predictions only)
1. In this model, combining a larger size with lower solidity **does not** produce the TSR 3–4 operation typical of low-solidity Darrieus rotors. Cp falls with TSR on both routes, and the best value is +0.07 (XFOIL-only, TSR 2).
2. **Geometric confound:** the wrap angle (122°) is held fixed while the radius grows about 4.6× and the height only 2×. The blades therefore become strongly inclined: an arc of about 1.2 m over 0.82 m of height. Inclined blades lose torque roughly with the cosine of the inclination, so this variant is not a clean "lower-solidity Darrieus".

## Why these results are provisional
- The ongoing preregistered benchmark against a measured helical rotor (`output/rotor_validation/20261121/cheng_helical/`) shows, in its first finished points, that QBlade's TSR dependence is wrong in this class of rotor. It **over-predicts at low TSR and under-predicts at higher TSR**. SU2 showed the same pattern earlier (`output/su2_rotor2d/20261120/REPORT.md`).
- Since every what-if (solidity, size, combined) depends on that TSR dependence, **their conclusions about which designs work are not reliable** until the evaluator is qualified (`plans/ASSUMPTION_REGISTER.md`, item R3).

No CAD, approved bounds or optimiser setting was changed.
