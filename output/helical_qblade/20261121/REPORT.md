# Corrected-representation 3D QBlade retest of the helical rotor

Date: 2026-11-20.
- Preregistration: [PREREGISTRATION.md](PREREGISTRATION.md), committed and pushed as `61640e4`.
- Code: `aero/helical_qblade_v2.py`. Results: `results.json`. Each case folder keeps its exact QBlade inputs and history.

## Verdict: FAIL on one gate (F4 circulation cap). Numerically the representation is now stable.

| Gate | Value | Result |
| --- | --- | --- |
| F2: all complete and periodic (≤ 0.01) | max \|change\| 0.0029 | pass |
| F3: 2.5° step at peak (TSR 1.0) | −0.2650 → −0.2654 | pass |
| F3: 40 panels at peak | −0.2650 → −0.2656 | pass |
| F4: Cp below Betz | yes | pass |
| F4: circulation iterations below cap (100) | **100 reached at TSR 1.0 and 1.5** | **fail** |

| TSR (R_ref 0.134 m, 6 m/s) | 1.0 | 1.5 | 2.0 | 2.5 |
| --- | ---: | ---: | ---: | ---: |
| Cp, corrected representation (hybrid polars, 2-point off) | −0.265 | −0.710 | −1.679 | −3.060 |
| Cp, original representation (NACA 0021, 12.8° twist), 2026-11-20 | 0.062 | 0.134 | −0.174 | −0.653 |
| Info: corrected, 2-point on, TSR 1.0 | −0.357 | | | |

## What changed and what it means
1. **Numerical stability is fixed.** The original representation failed F2 (TSR 3 drift −0.154) and F3 (40-panel change 0.021). The corrected one is insensitive to step and panel count (≤ 0.0007) and periodic everywhere. The circulation solver still hits its iteration cap in the deep-stall cases (TSR 1.0 and 1.5), so F4 fails as preregistered.
2. **The power is negative at every TSR, and the polar decides it.** A 2D check of the same mid-height section at the same operating Reynolds number and TSR 1.5 (ordering-test case `doe1105base_tsr1.5`) gives:
   - **hybrid polar: Cp −0.736**, the same as the 3D −0.71, so the 3D setup is consistent;
   - **XFOIL-only (unwrapped) polar: Cp +0.126.**

   At 6 m/s the blades run at Re ≈ 3.6e4 × TSR, about 4e4 to 9e4. In the Sheldahl tables used for stall at these Reynolds numbers, lift collapses just after a 6–8° stall: at 4e4, Cl falls from about 0.54 at 6° to about 0.02 at 12°. XFOIL instead keeps lift rising toward 20°.
3. **Interpretation, not established:** the sign of this rotor's power at 6 m/s depends on low-Reynolds stall behaviour that neither source captures reliably. Sheldahl's low-Re NACA 0021 tables are partly synthesized; XFOIL is shown to miss stall (`output/profile_polars/20261120/xfoil_reliability/REPORT.md`). This matches the general experience that very small Darrieus rotors perform poorly at chord Reynolds numbers below about 1e5. **It is a potential design-level limitation of this rotor size at 6 m/s**, not just a modelling issue.

## Scope
- QBlade model only. No CFD or measurement of this rotor exists yet.
- The ordering test's SU2 reference at the operating Reynolds number, with its Re 3.6e5 robustness check, will add evidence. Fully turbulent SA also delays stall at low Reynolds number, so it is not decisive on this point either.
- No CAD or approved input was changed.

## Suggested next step (within the approved 4–10 m/s range)
Repeat this 3D case at 4, 8 and 10 m/s, at the TSR of best Cp, with both polar routes. That shows how strongly Reynolds number drives the result inside the approved operating range, and whether the rotor has any positive-power window. It needs about 1 hour of single-thread QBlade.
