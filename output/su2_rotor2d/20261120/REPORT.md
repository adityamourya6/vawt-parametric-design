# SU2 2D URANS vs QBlade at c/R ≈ 0.8: result

Date: 2026-11-21. Preregistration: [PREREGISTRATION.md](PREREGISTRATION.md) (`d5323b8`), with amendments [A](PREREGISTRATION_A.md) (actual wrapped CAD section) and [B](PREREGISTRATION_B.md) (inner-iteration gate; failed numerics give "inconclusive"). Code: `aero/su2_rotor_campaign.py`. Data: `results.json`. All 11 cases ran to completion with exit code 0 and every expected step recorded. They finished at 00:51.

![comparison](comparison.png)

## Verdict: **inconclusive (numerics)**
The preregistered numerical gates failed, so the QBlade-vs-SU2 agreement gates cannot decide anything. This was expected after the partial-data dry run (2026-11-20). No gate was changed.

| Gate | Result | Value |
| --- | --- | --- |
| N1 CFD periodic (≤ 0.01) | **Fail** | control TSR 2.0: −0.019; target TSR 1.5 at dφ 1°: +0.0106. Others ≤ 0.005 |
| N2 time step (dφ 1° vs 2°, ≤ 0.02) | Pass | 0.294 vs 0.300 |
| N2 fine mesh (≤ 0.02) | Pass | 0.293 vs 0.300 |
| N3 QBlade periodic | Pass | |
| N4 inner iterations, mean (40 vs 20, ≤ 0.01) | **Fail** | 0.267 vs 0.300 (−0.033) |
| N4 inner iterations, azimuthal RMS (≤ 10% of peak-to-peak) | Pass | 0.040 vs 0.056 limit |
| AN1 design-section periodic (amendment A) | **Fail** | design TSR 1.5: −0.014 |

Agreement gates, reported for information only because the numerics failed:
- **A1** (|D| ≤ 0.325 at every target TSR): fails narrowly at TSR 2.0, where D = −0.334.
- **A2** (same best TSR): passes. Both pick TSR 1.0.

## Results (2D Cp per unit span, Re ωRc/ν = 3.6e5)
| Case | SU2 | QBlade | D = QBlade − SU2 |
| --- | ---: | ---: | ---: |
| Control c/R 0.28, TSR 1.5 | 0.242 | 0.255 | +0.013 |
| Control c/R 0.28, TSR 2.0 | 0.401 (not settled) | 0.184 | −0.217 |
| Target (straight NACA 0021, 12.8° pitch), TSR 1.0 | 0.340 | 0.394 | +0.054 |
| Target, TSR 1.5 | 0.300 | 0.152 | −0.148 |
| Target, TSR 2.0 | 0.110 | −0.224 | −0.334 |

**Actual wrapped CAD section (amendment A) and the QBlade representations of it** (information; the unwrapped-polar study's U1/U2 are inconclusive under its validity rule):

| TSR | SU2 design section | QBlade, unwrapped polar (CD_max 2) | QBlade, old NACA 0021 + 12.8° twist |
| --- | ---: | ---: | ---: |
| 1.0 | 0.165 | 0.251 | 0.397 |
| 1.5 | 0.205 (not settled) | 0.277 | 0.165 |
| 2.0 | −0.011 | 0.175 | −0.222 |

## Findings
1. **Inner-iteration error is the largest numerical uncertainty.** With 20 inner iterations, mean Cp is about 0.03 higher than with 40 (11% at target TSR 1.5). The azimuthal shape is unchanged. All 20-inner SU2 values carry roughly this bias. Mesh and time-step sensitivity are small (≤ 0.007).
2. **In the direction they move, QBlade and SU2 disagree more as TSR rises.** QBlade's power falls much faster with TSR than SU2's at c/R ≈ 0.8. This happens even at the control's TSR 2.0, though that point is not settled.
3. **The real wrapped section gives less 2D power than the straight pitched NACA 0021**, at every TSR. The amendment-A prediction (design higher than target at TSR 1.5 and 2.0) was **not supported**. Even at the high Reynolds number of these runs, the design section's power drops to about zero by TSR 2.0.
4. **The unwrapped-polar QBlade route ranks the TSRs like SU2 does** (both best at TSR 1.5). It is 0.07–0.19 too high, with the largest gap at TSR 2.0. The old representation was further off at TSR 1.0 and 2.0.
5. **Scope:** this is 2D, fully turbulent SA at Re 3.6e5, about 5× the real operating Reynolds number. Together with the measured NACA 0018 data (`output/profile_polars/20261120/low_re_measured_check/REPORT.md`), it points the same way: performance at the real Reynolds number will be lower than these values.

## Consequences for the ordering test (amendment R)
- The ordering test's reference-numerics gate R3 uses these c/R 0.8 cases. It **fails** on two counts: the N4 inner mean, and design-section periodicity. Under its preregistered rule, the ordering test can now only return **inconclusive (reference)**, whatever its own runs show.
- The 15 ordering SU2 runs are running now (about 18 hours). They can still provide an information-only SU2 ranking of the five designs.
- Getting a valid reference would need a new labelled amendment, for example 40 inner iterations. That roughly doubles the cost. It is a user decision.

## Not changed
CAD, approved bounds, the optimiser, and every gate.
