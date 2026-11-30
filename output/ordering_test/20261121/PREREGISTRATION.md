# Preregistered ordering test: does a fast evaluator rank actual helical designs like 2D CFD?

Written before any ordering-test CFD run, any per-design polar, and any QBlade run of these designs. Only meshes and the case plan exist (`cases_plan.json`). Criteria will not be changed after results are seen.

## Why
Bayesian optimisation needs an evaluator that **orders designs correctly**. The absolute Cp level is secondary. An independent review of this branch identified this as the decisive evidence. This test checks ordering on actual accepted designs, using their real wrapped sections at their real operating Reynolds number.

## Designs and sections
- **Five accepted designs**, chosen to span what a mid-height 2D slice can see:

  | Design | c/R | Unwrapped t/c | Residual pitch |
  | --- | ---: | ---: | ---: |
  | doe1105base | 0.80 | 13.5% | −1.3° |
  | doe1105c02 | 0.73 | 14.9% | −4.1° |
  | doe1105c03 | 0.81 | 11.0% | −0.5° |
  | doe1105c05 | 0.96 | 12.0% | +4.6° |
  | doe1105c08 | 0.93 | 15.2% | +1.9° |

- **Section:** station 8 (mid-height) of each design's accepted export, placed exactly as in the CAD (`aero/su2_rotor2d.cad_section_shapes`).
- **Limits:** a mid-height slice cannot see total twist, twist distribution or end effects. A pass covers sectional ordering only. Total twist and twist distribution need a separate 3D check.

## Reference: SU2 2D URANS
- Settings identical to the main study's design-section cases: compressible SA, fully turbulent, Mach 0.05, 2° step, 20 inner iterations at CFL 100, 10 revolutions, base mesh rules.
- Meshes: 25,452–30,660 cells, minimum scaled Jacobian ≥ 0.206.
- **Operating condition:** 6 m/s; TSR_ref (on each design's outer swept radius) = 1.5 and 2.0. Blade-speed chord Reynolds number is 4.5e4–7.6e4. Cp uses 2·R_ref.
- **Reynolds-robustness cases:** the same five designs at TSR_ref 1.5 and Re 3.6e5.
- **Known limitation:** at Re about 5e4 the real flow is largely laminar or transitional, and fully turbulent SA does not model that. The reference is credible for ordering only if it passes R2 below.

## Fast evaluator under test: QBlade with unwrapped-section polars
- Per design: conformal unwrapping of station 8 and the fixed XFOIL recipe of `output/profile_polars/20261120/PREREGISTRATION.md`, at Re = 3e4, 6e4, 1e5 and 2e5, with Viterna CD_max = 2.0. Tables follow the same coverage rule: at least ±15°, gaps ≤ 2°.
- QBlade 2D-equivalent: LLFVW + OYE, 2-point correction off, H = 30c, 30 panels, 24 revolutions, mid-span Cp. Same ω, U, Re and Cp reference (2·R_ref) as SU2.
- A design whose polar has fewer than two qualifying tables in 3e4–1e5 counts as **not evaluable** by this route.

## Metric
For each design, Cp* = the larger of its Cp at TSR_ref 1.5 and 2.0.
- A pair of designs is **separable** if their reference Cp* values differ by more than 0.02 (the N2 resolution tolerance).
- A pair is **concordant** if both evaluators order it the same way.

## Gates
- **R1 (reference completion):** all 15 SU2 cases are complete (exit 0, all steps) and periodic (last-3 against previous-3 revolution Cp change ≤ 0.01).
- **R2 (reference robustness):** at TSR_ref 1.5, at least 80% of the pairs separable at operating Re are concordant between the operating-Re and Re 3.6e5 SU2 runs.
- **R3:** the main study's `numerics_pass` (N1–N4, same mesh and time rules) is true.
- If R1, R2 or R3 fails, the ordering test is **inconclusive**.
- **O0:** every design is evaluable by the fast route; otherwise the route **fails**.
- **O1:** the fast route's best design is the reference best, or is inside the set of designs not separable from the reference best.
- **O2:** at least 80% of the separable pairs are concordant. If there are no separable pairs, the verdict is inconclusive, because the reference cannot distinguish the designs.
- **Pass** = R1–R3, O0, O1 and O2 all hold.

## Interpretation
- **Pass:** the fast route orders these designs' mid-height sections like 2D CFD, at the operating Reynolds number. This is sectional evidence only: twist and 3D effects still need checking.
- **Fail:** the fast route should not drive optimisation. The alternatives are SU2-based evaluation (slow) or a different fast model.
- **Reported in every case:** the reference ordering itself, which is information about the designs (within the stated limits).
