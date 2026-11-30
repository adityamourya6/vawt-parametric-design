# GPU vs CPU test: result (preregistration: ../PREREGISTRATION_D_gpu.md)

**Set-up:** the same Cheng mesh-B state after revolution 3, the same settings, 20 time steps on each solver.

| | GPU (RTX 3060 Laptop, native GPU solver) | CPU (4 processes) |
| --- | --- | --- |
| Seconds per step | **5.68** | **44.31** |
| Started and ran | yes | yes |

## Preregistered rule
| Test | Limit | Result | |
| --- | --- | --- | --- |
| Speed-up | ≥ 2 | **7.80** | pass |
| \|mean Cq GPU − mean Cq CPU\| | ≤ 0.005 | 0.0108 | **fail** |
| RMS per-step ΔCq | ≤ 0.01 | 0.0114 | **fail** |

**Verdict: FAIL.** The design runs stay on the CPU solver, as preregistered.

## Observations (not part of the rule)
- **GPU solver settings:** it replaced two settings it does not support.
  - The flow scheme went from coupled to **SIMPLE**.
  - Warped-face gradient correction was turned **off**.
  - The two runs are therefore not the same numerical method.
- **Torque history:** both curves have the same shape. The GPU torque is consistently less negative, by about 0.006 to 0.017 in Cq. That is about 0.016 in Cp on the mean.
  - Cq per step, GPU: −0.131 … −0.078. CPU: −0.143 … −0.094.
- **Sign check, confirmed from our own read of the saved case:**
  - mesh motion about (0, 1, 0) through the origin, at ω = 63.4057 rad/s;
  - the torque report about (0, 1, 0), using the 16 blade zones plus 6 interface-related zones.
- **Scope:** 20 steps (40°) from one state, on one case.
