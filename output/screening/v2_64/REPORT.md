# 64-design QBlade screen v2: result (2026-11-23)

- **Protocol:** `plans/SCREEN_AND_CONFIRM.md`, amendments A2, A4 and A5. The settings were unchanged after the settings-vs-Fluent comparison (`rotor_validation/20261123/qblade_vs_fluent/REPORT.md`).
- **Data:** `distributed/manifest_screen_v2_64_merged.json`. The merge reports 64 rows, 0 missing, 0 rejected and 0 conflicts. Summary: `summary.json` (`python -m aero.screen_v2_analysis`).
- **Run:** one PC with two OpenCL devices. The AMD slice finished at 13:45 and the RTX slice at 13:50.
- **Label:** QBlade screen, unvalidated (RMS 0.06–0.3 on measured rotors). The numbers rank designs only and are not performance. Ripple is "QBlade ripple, unvalidated": its ranking was reversed against Fluent at TSR 1.25.

## Validity
| Group | Count |
| --- | --- |
| Valid (all 3 TSR points periodic) | **55** |
| Geometry-infeasible: sampled outer radius above the 137.967 mm limit (#4, #24, #31, #40, #47) | 5 |
| Not periodic at one or two TSRs (#3, #12, #42, #52, all 4-blade) | 4 |
| Ripple-valid (≤ 5% window change at all 3 TSRs, A4) | **16 of 55** |

- 129 of the 165 valid points hit QBlade's 100-iteration circulation limit on some steps (up to 50 of 216 steps). Per A4 this is reported, not gated.

## Power (mean Cp over TSR 1.0, 1.25 and 1.5)
- **Best:** #39, mean Cp +0.036.
- **11 designs are within 0.04 of the best,** so the screen **does not resolve** them from each other (A5 threshold, an estimate). 8 of them are 2-blade.

| # | Blades | Radius (mm) | Twist (°) | Twist distribution | Chord scale | Thickness | Mean Cp | Cp at 1.0 / 1.25 / 1.5 | Ripple ΔCq | Ripple valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 39 | 2 | 129 | 105 | +0.29 | 1.09 | 0.86 | +0.036 | .002 / .038 / .069 | 0.194 | no |
| 16 | 2 | 125 | 126 | −0.38 | 1.08 | 0.96 | +0.034 | −.002 / .028 / .077 | 0.190 | yes |
| 6 | 2 | 117 | 141 | +0.31 | 1.09 | 1.10 | +0.024 | −.006 / .018 / .059 | 0.154 | yes |
| 57 | 2 | 117 | 108 | +0.07 | 1.13 | 0.95 | +0.022 | −.005 / .018 / .053 | 0.203 | no |
| 1 | 2 | 120 | 98 | +0.12 | 1.04 | 1.04 | +0.018 | −.011 / .020 / .043 | 0.214 | no |
| 9 | 2 | 116 | 116 | −0.35 | 1.18 | 0.89 | +0.017 | −.013 / .013 / .051 | 0.212 | yes |
| 32 | 2 | 126 | 134 | +0.09 | 1.03 | 0.82 | +0.017 | −.012 / .011 / .051 | 0.153 | no |
| 54 | 2 | 116 | 149 | −0.02 | 1.05 | 1.14 | +0.013 | −.012 / .006 / .046 | 0.129 | yes |
| 49 | 3 | 119 | 91 | −0.20 | 1.10 | 1.18 | +0.006 | −.006 / .018 / .007 | 0.153 | no |
| 11 | 3 | 123 | 104 | −0.10 | 1.06 | 1.11 | +0.005 | −.014 / .046 / −.018 | 0.164 | yes |
| 62 | 3 | 120 | 133 | +0.26 | 1.19 | 0.98 | +0.001 | −.006 / −.020 / .028 | 0.128 | yes |

## Ripple (ripple-valid designs only, lower is better)
- The lowest ripple values are #62 (0.128) and #54 (0.129). These two are not resolved from each other: the 5% convergence band alone is about ±0.006.
- Over all 55 valid designs, ripple is moderately anti-correlated with power (Spearman −0.41). Higher-power designs here tend to have **lower** ripple, so the two goals mostly agree.

## Trade-off (Pareto front, all 55 valid designs)
| # | Blades | Mean Cp | Ripple | Ripple valid |
| --- | --- | --- | --- | --- |
| 39 | 2 | +0.036 | 0.194 | no |
| 16 | 2 | +0.034 | 0.190 | yes |
| 6 | 2 | +0.024 | 0.154 | yes |
| 32 | 2 | +0.017 | 0.153 | no |
| 54 | 2 | +0.013 | 0.129 | yes |
| 62 | 3 | +0.001 | 0.128 | yes |
| 34 | 3 | −0.011 | 0.123 | no |
| 29 | 3 | −0.039 | 0.116 | no |
| 37 | 4 | −0.051 | 0.115 | no |

- **#6 and #54 are the balanced candidates.** Both are ripple-valid and within the 0.04 band of the best power, with ripple 19–34% below #39 and #16.
- Every power difference along the front from #39 to #62 is below 0.04, so the screen cannot tell those designs apart on power.

## What drives the screen numbers (Spearman over the 55 valid designs)
| Parameter | vs mean Cp | vs ripple |
| --- | --- | --- |
| Blade count | **−0.67** | −0.14 |
| Chord scale | **+0.64** | **−0.74** |
| Total twist | +0.08 | −0.31 |
| Twist distribution | −0.03 | −0.16 |
| Radius | +0.06 | +0.09 |
| Thickness | +0.01 | −0.14 |

| Blades | Valid designs | Median mean Cp | Best mean Cp | Median ripple |
| --- | --- | --- | --- | --- |
| 2 | 19 | −0.007 | +0.036 | 0.208 |
| 3 | 19 | −0.043 | +0.006 | 0.164 |
| 4 | 17 | −0.109 | −0.050 | 0.214 |

- In this screen, fewer blades and a larger chord raise Cp, and a larger chord lowers ripple. Radius, twist and thickness have little effect on Cp within the approved bounds.
- **Some support for the blade-count trend:** the three Fluent-checked designs have 2 (C08), 3 (baseline) and 4 (C02) blades. Fluent ranked them C08 > baseline > C02 at both TSRs, the same order as QBlade (`fluent3d/RESULTS_GPU_CAMPAIGN.md`). That is 3 designs, which also differ in other parameters, so it is consistent with the trend but does not prove it.

## Scope
- These are QBlade screening ranks only. The screen has not been validated on these designs.
- Fluent itself misses the measured Cheng rotor by 0.22 (`fluent3d/RESULTS_GPU_CAMPAIGN.md`), and its 2D validation (plan section 4) has not been run.
- The next protocol step is finalist selection (plan section 3: 6 by score with 0.1 spacing, plus 4 by k-means diversity) or Bayesian-optimisation rounds (section 2). Neither has been started.
