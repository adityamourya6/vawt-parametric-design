# Bayesian optimisation on the QBlade screen v2: result (2026-11-23)

- **Rules:** `PREREGISTRATION.md`. A6.1–A6.4 were fixed before any BO design ran. A6.5 and A6.5b are labelled post-hoc fixes after round 7 stalled. Budget, objective, surrogate and gate are unchanged.
- **Code:** `aero/bo_screen.py`, `aero/select_finalists.py` (`combined`).
- **Data:** `round_00` to `round_09` (manifest + merged results), `run.log`, `finalists.json`.
- **Label:** QBlade screen v2, unvalidated (RMS 0.06–0.3 on measured rotors). Ranks only. Ripple is unvalidated.

## 1. Pipeline check (before any real BO design)
| Surrogate (leave-one-out on 55 designs) | RMSE | Spearman | 95% coverage |
| --- | --- | --- | --- |
| Previous: Matérn 2.5, raw coordinates | 0.0130 | 0.970 | 0.91 |
| Matérn 2.5, blade count snapped | 0.0060 | 0.991 | 0.89 |
| **Matérn 1.5, snapped (chosen)** | **0.0056** | **0.992** | **0.95** |
| RBF, snapped | 0.0066 | 0.989 | 0.84 |

- Treating blade count as a category (snapping its coordinate to the bin centre) halved the surrogate error.
- **Synthetic test on Hartmann-6:** BO beat random sampling in 4 of 5 seeds and tied in 1. It closed 63% of the gap to the true optimum on average. This passes the preset rule (at least 4 of 5).

## 2. Defects found and fixed
1. **Smoke test, before any real design:** the surrogate pushed into the region the radius gate rejects, and all of the top 40 candidates failed it. Fix: multiply the acquisition by P(radius ≤ limit), using a quadratic radius model with LOO RMS 0.33 mm (A6.2).
2. **Round 7 (A6.5, A6.5b):** the best designs had moved onto the size limit. Expected improvement just outside the limit outweighed a near-zero P(radius), and gate rejections rose 12 → 29 → 40+. Refitting the radius model on the rejections did not help. Removing candidates the model places outside the limit before ranking did: rounds 7–9 had 0 gate rejections.

## 3. Real BO run (10 rounds × 2 designs, two GPUs, about 3–5 min per round)
- **All 20 designs were valid** (periodic at every TSR), and 13 of 20 were ripple-valid.
- **Best:** #1004 (round 2), mean Cp **+0.0417**, against +0.0365 for the best of the 64 Sobol designs.
  - The gain is **+0.005, below the 0.04 resolution band: not resolved.** It may reflect QBlade model error as much as a better rotor.
- After round 2, no design beat #1004, so the search had levelled off within this budget.
- **Prediction quality:** BO predicted each design's screen Cp with RMS error **0.002** (mean bias +0.0004). All 20 results fell inside the 95% prediction interval; mean |z| was 0.38, so the intervals were somewhat wide.
- **Where BO went:**
  - 19 of 20 designs have 2 blades.
  - Chord scale is 1.09–1.19.
  - 17 of 20 have a sampled outer radius within 1.5 mm of the 137.967 mm limit.
  - So the screen's best region is large-chord 2-blade rotors pressed against the size limit.

## 4. Finalists (A6.4: plan section 3 rule on all 75 valid designs)
| # | Chosen by | Mean Cp | Ripple | Ripple valid | Radius (mm) | Twist (°) | Twist distribution | Chord | Thickness |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1004 | score 1 | +0.042 | 0.171 | no | 126 | 140 | −0.38 | 1.13 | 0.99 |
| 1019 | score 2 | +0.041 | 0.148 | yes | 119 | 146 | −0.33 | 1.19 | 1.20 |
| 1003 | score 3 | +0.041 | 0.192 | yes | 126 | 97 | +0.38 | 1.13 | 1.00 |
| 1002 | score 4 | +0.041 | 0.232 | yes | 124 | 93 | −0.30 | 1.12 | 1.18 |
| 1017 | score 5 | +0.041 | 0.151 | yes | 120 | 145 | −0.26 | 1.16 | 1.20 |
| 1013 | score 6 | +0.041 | 0.156 | no | 123 | 128 | +0.38 | 1.14 | 1.19 |
| 1000 | diversity 0 | +0.040 | 0.161 | yes | 123 | 132 | −0.09 | 1.13 | 1.20 |
| 1011 | diversity 1 | +0.040 | 0.234 | yes | 130 | 103 | −0.31 | 1.09 | 0.85 |
| 1001 | diversity 2 | +0.040 | 0.215 | yes | 121 | 90 | +0.05 | 1.17 | 1.13 |
| 1006 | diversity 3 | +0.035 | 0.150 | yes | 126 | 149 | +0.38 | 1.09 | 1.13 |

All have 2 blades. The radius column is the guide radius; the blade's outer radius is larger.

- The spacing rule skipped nothing; the closest pair is 0.114 apart in the unit cube.
- Using the raw stored coordinates instead of snapped ones gives the **same 10**.
- **All 10 are BO designs, all have 2 blades, and they span only 0.035–0.042 in screen Cp, well inside the 0.04 band.** The screen does not separate them.
- Compared with the 64-only pick (`v2_64/FINALISTS.md`):
  - every one of those 10 is replaced;
  - the two 3-blade picks (#62, #49) and the lowest-ripple designs (#62, #54) are no longer in the set.
- **Consequence for Fluent:** these finalists test the best region the screen found. They cannot test whether QBlade's blade-count or chord trend is right, because every finalist shares those traits.

## Scope
- These are screening ranks on an unvalidated evaluator.
- The geometry gate is the sampled 65-height radius (it agreed with the CAD bound to 0.0013 mm on ten earlier designs). Finalists still need the native CAD build and the conservative envelope check.
- Fluent prerequisites are unchanged (plan section 4: 2D validation first).

## 5. Contrast designs added (A6.6, user decision)
These designs go to Fluent alongside the 10 finalists, so the run can test the screen's trend and not only rank inside one corner. Fluent list: **13 designs**.

| # | Why | Blades | Mean Cp | Ripple | Ripple valid | Guide radius (mm) | Chord | Thickness | Outer radius (mm) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 62 | 3 blades, lowest ripple | 3 | +0.001 | 0.128 | yes | 120 | 1.19 | 0.98 | 137.25 |
| 54 | 2 blades, narrower chord, low ripple | 2 | +0.013 | 0.129 | yes | 116 | 1.05 | 1.14 | 127.90 |
| 51 | best 4-blade | 4 | −0.050 | 0.125 | no | 121 | 1.17 | 0.81 | 136.26 |

- **Reading rule, fixed before any Fluent run:** if any contrast design beats the best BO finalist in Fluent, the screen's trend is reported as contradicted, and the finalist choice goes back to the user.
- #1014 (best 3-blade overall, +0.0215) was not added; it is noted in A6.6.
