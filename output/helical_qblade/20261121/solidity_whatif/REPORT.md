# What-if: same helical sections at lower solidity (information study)

Date: 2026-11-20. Scope: [SCOPE.md](SCOPE.md), written before the runs, no acceptance gate. Code: `aero/solidity_whatif.py`. Data: `results.json`. 32 QBlade LLFVW + OYE runs at 6 m/s, 24 revolutions, Cp = mean of the last 3 revolutions.

![Cp vs solidity](cp_vs_solidity.png)

Current design for reference: c/R ≈ 0.80, N = 3 (σ ≈ 1.1). Best values were hybrid −0.265 (TSR 1.0) and XFOIL-only +0.044 (TSR 1.0).

| Polar route | Variant (c/R, N) | σ = Nc/2R | TSR 1.5 | TSR 2.0 | TSR 2.5 | TSR 3.0 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Hybrid (realistic low-Re stall) | 0.50, 3 | 0.75 | −0.443* | −1.086 | −2.009 | −3.047 |
| | 0.35, 3 | 0.53 | −0.301* | −0.755 | −1.426 | −2.176 |
| | 0.25, 3 | 0.38 | −0.208* | −0.528 | −1.022 | −1.575 |
| | 0.35, 2 | 0.35 | −0.193 | −0.493 | −0.954 | −1.473 |
| XFOIL-only (optimistic stall) | 0.50, 3 | 0.75 | +0.045 | −0.097 | −0.285 | −0.536 |
| | 0.35, 3 | 0.53 | +0.049 | −0.029 | −0.181 | −0.348 |
| | 0.25, 3 | 0.38 | +0.037 | +0.003 | −0.120 | −0.247 |
| | 0.35, 2 | 0.35 | +0.041 | +0.012 | −0.101 | −0.218 |

\* The circulation solver reached its 100-iteration cap. All 32 points are periodic (window change ≤ 0.01).

## Findings
1. **Lowering solidity alone does not rescue these sections.** Even at σ ≈ 0.35 (a conventional Darrieus value) the optimistic polar gives at most Cp ≈ +0.05, the same as the current design. The realistic-stall polar stays negative everywhere.
2. Lower solidity makes the losses at higher TSR smaller, but **the curves still fall with TSR from 1.5 upward**. A healthy low-solidity Darrieus peaks around TSR 3–5. A curve that falls this early means drag dominates, not blockage.
3. With TSR fixed on the scaled radius, blade speed and blade Reynolds number (about 5e4–1e5) are unchanged. The common factor across all variants is the **low-Reynolds section behaviour: high drag and early stall in the polars**.

## Correction to an earlier interpretation
The wind-sweep report ([../wind_sweep/REPORT.md](../wind_sweep/REPORT.md)) said the outcome "appears to be" limited mainly by very high solidity. **This study does not support that.** In this model, the main limit is the section aerodynamics at the operating Reynolds number. Solidity is a secondary factor. The wind-sweep report now carries a pointer to this correction.

## Scope and caveats
- These are hypothetical geometries: radius is scaled with the same chord, twist, height and wrap angle. Native CAD, the envelope and supports were not checked. A larger rotor also sweeps more area.
- This is a model prediction. QBlade is unvalidated for helical blades and at this Reynolds number. The polars are XFOIL-based (stall delayed) or a hybrid using Sheldahl stall data (measured at higher Re). Neither has been checked against measurements at Re 5e4–1e5 for these sections.
- No CAD, approved bound or optimiser setting was changed.

## What this suggests (user decision, not acted on)
- Widening the design space toward lower solidity is **not enough on its own**, by this model.
- Levers that address the actual limit are blade Reynolds number (a larger rotor, or a higher design wind) and section choice: thinner, low-Re-tolerant profiles in place of the current thick wrapped sections. Both change the approved scope, so they need your approval.
- Independent evidence is still pending. The SU2 2D runs, now in progress, will show whether CFD agrees with the polar-based routes about the section drag and stall at this Reynolds number.
