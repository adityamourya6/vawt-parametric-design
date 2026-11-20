# Patched E387 mesh at 301 requested updates

The revised mesh completed 301 of 301 requested updates in 19.9 minutes. The solver and checkpoint integrity checks passed. The combined steady numerical screen did not pass.

Both cases use the same freestream initialization, Reynolds number of 200000, 2.04-degree incidence and CFL of 20. The control is the archived original mesh. The candidate combines a changed fan mesh with three relocated interior vertices.

| Final 100-update relative span | Original mesh | Patched mesh | Limit |
|---|---:|---:|---:|
| CL | 11.765% | 11.749% | <0.1% |
| CD | 23.931% | 23.886% | <0.1% |
| CMz | 5.375% | 6.598% | <0.1% |

| Largest successive window-mean change | Original mesh | Patched mesh | Limit |
|---|---:|---:|---:|
| CL | 15.578% | 15.724% | <0.1% |
| CD | 245.081% | 244.914% | <0.1% |
| CMz | 55.749% | 55.854% | <0.1% |

| Worst log10 RMS residual over final 100 updates | Original mesh | Patched mesh | Limit |
|---|---:|---:|---:|
| rms[Rho] | -8.9641 | -5.3780 | ≤-13 |
| rms[LM_1] | -5.4070 | -5.4374 | ≤-6 |
| rms[LM_2] | -2.0535 | -0.9659 | ≤-6 |

Inner target misses (flow, turbulence, transition): 0, 0, 0.

The measured response applies to this mesh comparison at the specified update budget. Physical accuracy, the actual rotor airfoil polars and DMS optimization labels remain unverified.

![Force and residual histories](comparison.png)
