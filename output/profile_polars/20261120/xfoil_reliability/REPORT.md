# XFOIL reliability for thick symmetric foils at this project's Reynolds numbers

Date: 2026-11-20. Code: `aero/profile_polars.xfoil_reliability_check()`. Results: `summary.json`.

## Method
The fixed XFOIL recipe used for the unwrapped helical sections was run on a closed-trailing-edge **NACA 0021** at Re 3e4, 6e4, 1e5 and 2.7e5.
- Recipe: ncrit 9, 300 iterations, 0.5° sweeps to ±25°, starting variants (0°, 200), (3°, 200), (3°, 160).
- Comparisons:
  - with the archived measured NACA 0021 data at Re 2.7e5 (`references/aero/naca0021_nlr311`);
  - with the symmetry requirement Cl(α) = −Cl(−α).

## Results
| Re | Converged range | Max gap | Cl(0) | Max \|Cl(α)+Cl(−α)\|, 0–10° |
| ---: | --- | ---: | ---: | ---: |
| 3e4 | −25° to +4.5° | 3.0° | −0.0003 | n/a (positive side fails) |
| 6e4 | ±25° | 3.0° | −0.0013 | **0.284** |
| 1e5 | ±25° | 1.5° | 0.0000 | 0.0003 |
| 2.7e5 | ±25° | 1.0° | 0.0000 | 0.0005 |

At Re 2.7e5 against measurement:
- **Attached flow:** lift agrees to about ±0.05 up to 12.6° (measured Cl_max 1.08 at 12.6°).
- **Stall missed:** measured lift collapses to about 0.4 by 17°. XFOIL keeps Cl ≈ 1.1 to 20°, with its maximum 1.17 at 20°.
- **Post-stall drag:** XFOIL is 2–4× low, for example 0.060 against 0.236 at 17.5°, and 0.25 against 0.40 at 24.9°.

## Conclusions
1. XFOIL has no symmetric-foil bias, so the unwrapped helical foil's Cl(0) of −0.26 to −0.33 at Re 3e4–6e4 is driven by that foil's about 1% camber. The magnitude is not trustworthy, because at Re ≤ 6e4 XFOIL also finds non-unique, sweep-dependent solutions (0.28 asymmetry on a symmetric foil).
2. **The XFOIL + Viterna polars miss stall.** The Viterna extension starts from XFOIL's last converged point (about 25°), so the delayed stall carries straight into the 360° polar. At TSR 1.5–2 the blades exceed 20° over much of each revolution. This is likely the dominant polar error for this rotor.
3. Consequences for the QBlade unwrapped route:
   - The preregistered tests (`../PREREGISTRATION.md`, `output/ordering_test/20261121/PREREGISTRATION.md`) evaluate the route **as specified** and are not changed.
   - A better-founded polar would combine XFOIL in the attached range with **measured stall and post-stall behaviour** from thick symmetric foils (NACA 0015/0018/0021 data). It would need its own preregistration.

## Scope
This compares one foil at one measured Reynolds number. The measured file's provenance is described in its README: some rows may be synthesized. No CAD or evaluator gate was changed.
