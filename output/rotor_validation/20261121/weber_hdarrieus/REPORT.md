# QBlade polar routes vs a measured straight H-rotor (second benchmark): result

Date: 2026-11-21. Preregistrations:
- [PREREGISTRATION.md](PREREGISTRATION.md) (`b72cf72`, before any run);
- amendment L, [PREREGISTRATION_LOWTSR.md](PREREGISTRATION_LOWTSR.md) (`98e3ba0`), committed after the runs finished but **before any result was read** (blinding statement inside).

Code: `aero/weber_benchmark.py`. Data: `results.json`.

![Cp vs measured](cp_vs_measured.png)

| Tip speed ratio | 0.50 | 0.75 | 1.00 | 1.25 | 1.50 | 1.75 | 2.00 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Measured** | 0.046 | 0.105 | 0.164 | 0.207 | 0.222 | (curve ends at 1.66) | |
| X: XFOIL-only | 0.043 | 0.110 | 0.237 | 0.303 | 0.277 | 0.157 | 0.004 |
| H: hybrid (XFOIL + Sheldahl stall) | 0.021 | 0.068 | 0.163 | 0.228 | 0.179 | 0.017 | −0.181 |
| S: Sheldahl NACA 0018 tables | −0.003 | 0.013 | 0.055 | 0.085 | 0.120 | −0.028 | −0.210 |

All points are periodic.

## Original preregistered gates
| Route | Peak location | Peak level (±0.04 of 0.222) | RMS ≤ 0.04 | Pass |
| --- | --- | --- | --- | --- |
| X | pass (1.25) | fail (0.303) | fail (0.059) | **No** |
| H | pass (1.25) | pass (0.228) | pass (0.029) | **Yes** |
| S | pass (1.50) | fail (0.120) | fail (0.098) | **No** |

**Combined verdict (rule fixed in advance: a route must pass both benchmarks):**
- **no route qualifies.**
- Hybrid passes the H-rotor and fails the helical rotor.
- The Sheldahl tables fit the helical rotor below 1.5 and fail the H-rotor.

## Amendment L (route S restricted to tip speed ratio ≤ 1.5): **fails**
- **Errors:** −0.049, −0.092, −0.109, −0.122, −0.102. L1 fails at all five points, and the RMS is 0.098 (limit 0.03).
- **Hybrid, for information:**
  - the errors are −0.025, −0.037, −0.001, +0.021, −0.043, with an RMS of 0.029;
  - it fails L1 by 0.003 at 1.50;
  - it fails L3, because it falls from 0.228 to 0.179 between 1.25 and 1.50 while the measurement still rises.

## Findings
1. **The route that fits one rotor fails the other.** With the same model settings, no single airfoil data set reproduces both measured rotors. The good fit of route S below 1.5 on the helical rotor did **not** carry over, which confirms that choosing that range after seeing the data would have been misleading.
2. **The fall-off with tip speed ratio also occurs on straight blades,** less severely. Every route peaks at 1.25–1.5 and drops quickly above it, so the high-speed weakness is not specific to helical blades.
3. **QBlade is not qualified as the fast evaluator in any range** by the preregistered rules.

## Limits
- Two rotors.
- Curves digitised from figures, with experimental uncertainties not stated.
- QBlade has no end plates, while the H-rotor had them.
- The source attributes the H-rotor experiment inconsistently.
