# QBlade settings vs Fluent on baseline, C02 and C08: result

- **Rule:** [SELECTION_RULE.md](SELECTION_RULE.md), with amendment 1. It was fixed before any configuration other than the screen setting had results.
- **Data:** `results.json`.
- **Scope:** exploratory comparison with Fluent GPU at TSR 1.25 and 1.5, 6 points. Fluent itself is not validated, so this shows agreement with our CFD, not accuracy.

| Setting | Score (screen = 2.00) | Cp MAE | Cp bias | Ripple MAE | Fluent Cp ranking (TSR 1.25 / 1.5) | All periodic |
| --- | --- | --- | --- | --- | --- | --- |
| OYE time constant 4 | **1.96** | 0.045 | −0.032 | 0.116 | yes / yes | yes |
| **Screen (2-pt off, OYE 8, 5°)** | **2.00** | 0.047 | −0.034 | 0.116 | yes / yes | yes |
| OYE time constant 12 | 2.02 | 0.047 | −0.037 | 0.119 | yes / yes | yes |
| Time step 2.5° | 2.09 | **0.043** | −0.020 | 0.137 | **no** / yes | yes |
| Dynamic stall off | 2.69 | 0.115 | −0.115 | **0.030** | yes / yes | yes |
| 2-pt on + 2.5° | 7.14 | 0.322 | −0.322 | 0.040 | yes / yes | yes |
| 2-point correction on | 8.20 | 0.369 | −0.369 | 0.046 | yes / yes | yes |

## Selection
- OYE 4 scores 1.96 and the screen setting 2.00, so they are tied (within 0.05).
- Both reproduce Fluent's Cp ranking at both TSRs.
- The tie goes to fewer changes, so **the winner is the current screen setting.** The 64-design screen continues unchanged.

## Readings
- **No setting matches Fluent on both power and ripple.**
  - The settings that bring ripple close to Fluent (dynamic stall off, 2-point correction on) push Cp 0.1–0.4 below Fluent.
  - The settings that keep Cp close leave ripple about 0.12 too high.
- **A 2.5° step barely helps.** Cp MAE improves by 0.004, ripple gets worse, the TSR 1.25 ranking breaks, and each case costs about 6× the time.
- **The dynamic-stall time constant makes almost no difference** in the range 4–12 (≤ 0.004 in score terms).
- **QBlade ripple stays unreliable** for this comparison: in the winning setting the ripple ranking is reversed at TSR 1.25 (τ = −1). Ripple values from the screen are labelled "QBlade ripple, unvalidated" (screen amendment A5).
