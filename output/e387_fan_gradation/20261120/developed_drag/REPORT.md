# E387 drag budget later in the solver trajectory

The original mesh was restarted at update 301 with CFL 200 and a linear iteration cap of 200. The table uses cumulative solver updates. The continuation contains 301 consecutive local updates. Both state age and numerical settings differ from the early CFL 20 run.

| Cumulative updates | Total drag change | Pressure | Tangential friction | Remainder |
|---|---:|---:|---:|---:|
| 352-402 | -0.01412358 | -0.00124405 | -0.01288089 | 0.00000136 |
| 402-452 | -0.00858371 | -0.00194842 | -0.00663455 | -0.00000074 |
| 452-502 | -0.00642537 | -0.00232618 | -0.00409909 | -0.00000011 |
| 502-552 | -0.00372110 | -0.00091790 | -0.00280309 | -0.00000011 |
| 552-602 | -0.00108167 | 0.00098130 | -0.00206286 | -0.00000012 |
| 502-602 | -0.00480277 | 0.00006341 | -0.00486595 | -0.00000023 |
| 352-602 | -0.03393544 | -0.00545524 | -0.02848047 | 0.00000028 |

Friction accounts for 101.32% of the signed net drag change over updates 502 to 602.

Pressure accounts for -1.32% of the signed net drag change over updates 502 to 602.

The five short intervals sum to the full 250-update difference. A signed share above 100% indicates that other contributions offset part of that change. These are steady-solver iterations. The archived convergence thresholds and physical-validation requirements still apply.
