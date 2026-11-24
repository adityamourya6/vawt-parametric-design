# Fluent proof test: 3 screen picks vs the baseline (amendment A7): result

- **Rules:** `PREREGISTRATION.md`, fixed before the runs.
- **Data:** `results.json`, `runs/*/status.json`, `queue.log`.
- **Finished:** 2026-11-24.
- **Set-up:** 3D Fluent, GPU solver, blades only, same pipeline and settings as the baseline runs (amendment E), U = 6 m/s. All 6 runs verified complete and settled.

## Verdicts
| Pick | Rule | TSR 1.25 | TSR 1.5 | **Shown better than baseline** |
| --- | --- | --- | --- | --- |
| **#1004 (power)** | Cp ≥ baseline + 0.01 at both TSRs | +0.0604 vs −0.0081 (**+0.068**) | +0.0393 vs −0.0486 (**+0.088**) | **Yes** |
| **#62 (ripple)** | ripple ≤ 0.9 × baseline at both TSRs | 0.0131 vs 0.0312 (**0.42×**) | 0.0074 vs 0.0209 (**0.35×**) | **Yes** |
| #1019 (balanced) | power better **and** ripple ≤ 1.1 × baseline at both TSRs | power +0.052, ripple **4.3×** | power +0.065, ripple **6.3×** | **No** (ripple) |

**Under the rule fixed before the runs, optimisation is shown in power (#1004) and in ripple (#62).** The balanced pick improves power but not ripple, so it fails its stricter two-part rule.

## Shaft power at 6 m/s (blades only, `aero/performance.py`)
| TSR | Baseline | #1004 | #62 | #1019 |
| --- | --- | --- | --- | --- |
| 1.25 | −0.12 W | **+0.90 W** | +0.47 W | +0.65 W |
| 1.5 | −0.71 W | **+0.59 W** | −0.23 W | +0.24 W |

All three picks beat the baseline in Cp at both TSRs (+0.034 to +0.088), including #62, which was chosen for ripple.

## Readings
- **2-blade designs (#1004, #1019) trade ripple for power:** their torque ripple is 4–6× the baseline's.
- **The 3-blade #62 is smoother than the baseline** (ripple 35–42% of it) and still gains power. QBlade picked it for ripple and Fluent agrees on the direction, even though QBlade's ripple ranking had been unreliable on the earlier three designs.
- **QBlade's ordering of the picks by power** (#1004 > #1019 > #62) **matches Fluent** at both TSRs.

## Limits
- **Mesh:** #1004 is on a 7 mm mesh (its 6 mm mesh failed); the baseline is on 6 mm. A mesh difference can shift Cp, but #1004's margins (+0.068, +0.088) are far above the 0.01 rule.
- **Struts:** blades only. The strut loss is being measured in the strut pilot now. 2-blade rotors carry 4 arms, against 6 for the baseline.
- **Validation:** Fluent under-predicts Cheng's measured rotor by 0.22 in Cp. These are relative gains in the same unvalidated CFD, not absolute rotor performance.
- **Scale:** 3 designs at 2 TSRs is a demonstration, not a statistical test.
