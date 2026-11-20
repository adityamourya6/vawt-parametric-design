# First-order flow reconstruction from the E387 native602 state

The original solver and the diagnostic branch completed ten matched CFL20 updates. Only MUSCL_FLOW changed. All six integrity checks passed, including the common restart, zero linear-target misses and the finite endpoint. The joint suppression screen failed.

| Drag diagnostic | Second-order control | First-order test |
|---|---:|---:|
| Increment sign reversals (8 possible) | 8 | 2 |
| Fitted alternating peak-to-peak | 0.00013524 | 0.00389499 |
| Last drag coefficient | 0.01953709 | 0.10495038 |
| Last printed pressure drag | 0.003454 | 0.088732 |
| Last printed viscous drag | 0.016083 | 0.016218 |

The fitted amplitude was 28.80 times the control. A large startup trend after switching operators can leak into this fit, so that ratio is not a measurement of a physical oscillation. The printed pressure term accounts for 99.84% of the paired endpoint drag difference. A direct least-squares fit and both printed endpoint totals independently reproduce the recorded metrics.

Retain second-order reconstruction. This ten-update diagnostic cannot qualify drag, prove the cause of the original oscillation, or show whether the alternatives approach the same solution under refinement. The longer-window wall-friction drift remains unresolved.
