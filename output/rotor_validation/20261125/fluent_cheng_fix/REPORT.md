# Amendment F result: Fluent on Cheng's rotor, wall y+ and time-step checks

Preregistration: [PREREGISTRATION.md](PREREGISTRATION.md) (commit `3b4dbd4`, pushed before any run). Data: `RESULT.json`, `yplus_meshB.json`, `f2_1deg_30it/status.json`.
Run 2026-11-25. The first F2 attempt was lost in a laptop crash at step 223/720; it was rerun from the same saved start state.

## F1: blade y+ on mesh B (diagnostic)
| | First mesh | Mesh B |
| --- | --- | --- |
| y+ median | 10.9 | 23.2 |
| y+ 5th–95th percentile | 3.0–29.2 | 5.9–45.6 |
| Share of blade faces below 30 | 96% | 68% |
| Settled Cp (measured 0.105) | −0.108 | −0.117 |

Doubling the wall y+ moved Cp by −0.009, so the near-wall resolution is not the main cause of the gap.

## F2: time step and inner iterations
From the settled mesh-B state, switching from 2° / 15 iterations to **1° / 30 iterations** per step (all else unchanged):

| Revolution | Cp |
| --- | --- |
| 1 (absorbs the switch) | −0.124 |
| 2 (F2 value) | **−0.120** |

- Change against the 2° value (−0.117): **−0.003**, below the preregistered 0.04 threshold. **Time step and iteration count are ruled out as the main cause.**
- Error against the measurement: **−0.225**. Validation gate (|Cp − 0.105| ≤ 0.04): **fail**.

## What remains (per the preregistered rule, next is F3)
The gap is not from wall y+, blade surface size, time step or inner iterations. The remaining candidates are the physics model (no laminar-turbulent transition at chord Re ≈ 6e4; transition models need y+ ≈ 1, which the Student cell cap prevents on the full rotor) and things not yet checked (inlet turbulence decay, the measurement's own conditions such as blockage and the assumed 0.9 conversion efficiency).

Scope: one rotor, one TSR, 3D CFD under the Student cell cap. Our designs' Fluent numbers stay comparison-only.
