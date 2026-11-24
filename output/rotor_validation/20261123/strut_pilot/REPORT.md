# Fluent strut pilot: baseline with arms and shaft (A12): result

- **Rule:** `PREREGISTRATION.md`, fixed before the run.
- **Data:** `runs/basestrut_tsr1.25_gpu/status.json` and `pilot.log`; the blades-only reference is `20261121/fluent3d/runs/doe1105base_tsr1.25_gpu`.

## Results (TSR 1.25, U = 6 m/s, GPU solver, same set-up as the blades-only baseline)
| | Blades only | With 6 arms and shaft |
| --- | --- | --- |
| Mesh | 6 mm, 531,196 cells | 6 mm, **1,024,908 cells** |
| Walls in the torque report | 18 | 58 (blades + arms + shaft) |
| Time per revolution | about 0.12–0.17 h | about 0.44 h (the GPU was also shared with QBlade) |
| Cp, last 3 revolutions | −0.00813 | −0.00734 |
| Ripple ΔCq, last 3 revolutions | 0.0312 | 0.0312 |
| Settled | yes (change −0.0071) | yes (change −0.0055) |

**Fluent strut loss = −0.0008 Cp**: zero within the run-to-run scatter (late-revolution differences of ±0.001). Ripple is unchanged.

## Answers to the three questions
1. **Does the full rotor mesh?** Yes: at 6 mm, 1.02 M cells, first try.
2. **Strut loss in our Fluent set-up:** about 0, no worse than −0.001 to +0.001 at this point.
3. **QBlade comparison: not consistent.** QBlade's arm loss on the same rotor and point is 0.0039 (NACA 0021 tables) to 0.0093 (Cd 0.08, the v3 setting). Fluent shows about 0. Under the A12 rule, **the QBlade strut setting has to be revisited.**

## Possible reasons (not separated by this pilot)
- **The real arm drag is low:** a slim 30 × 8 mm horizontal ellipse, so the assumed Cd 0.08 is too high.
- **The 6 mm surface mesh under-resolves the 8 mm-thick arms.** Their drag could be under-predicted. A finer arm mesh would test this.

## Consequences (decisions recorded separately)
- **v3 dataset (Cd 0.08):** QBlade charges about 0.004–0.009 per rotor for arms that Fluent shows as about 0. This is below the screen's 0.04 resolution, but it penalises 3- and 4-blade designs slightly more, because they have more arms.
- **Option A (finalists with struts in Fluent)** is technically feasible, but each run costs about 2× the blades-only time. Fluent shows a strut effect of about 0.001, so blades-only finalists plus this measured effect lose little. The choice is the user's.
- **Scope:** one rotor at one TSR, unvalidated CFD.
