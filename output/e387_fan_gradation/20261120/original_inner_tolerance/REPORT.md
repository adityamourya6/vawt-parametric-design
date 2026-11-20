# Inner-solve tolerance sensitivity on the original E387 mesh

Both cases start from the same original-mesh state after 301 updates. The trial tightens LINEAR_SOLVER_ERROR from 1e-6 to 1e-8 for ten matched updates at CFL20. The cap of 200 linear iterations and the spatial discretization are identical.

| Coefficient | Control range over 10 updates | Maximum paired difference | Difference as % of control range |
|---|---:|---:|---:|
| CL | 0.0041174045 | 1.232e-07 | 0.0029922% |
| CD | 0.0017610951 | 1.992e-08 | 0.0011311% |
| CMz | 0.00023651303 | 9.459e-08 | 0.039994% |

| Outer equation | Maximum paired log10 RMS difference |
|---|---:|
| rms[Rho] | 1.35e-07 |
| rms[LM_1] | 8.49e-07 |
| rms[LM_2] | 1.14e-07 |

Run checks

- batch_complete: True
- same_start: True
- paired_settings: True
- consecutive: True
- control_targets: True
- tightened_targets: True
- checked_endpoint: True

The 100-fold tighter inner tolerance met the local insensitivity criteria on the original mesh. This ten-update comparison cannot establish eventual convergence. No polar coefficients were released.
