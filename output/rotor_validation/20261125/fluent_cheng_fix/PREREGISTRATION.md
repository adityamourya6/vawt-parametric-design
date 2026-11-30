# Preregistration: why is Fluent 0.22 low on Cheng's rotor? (amendment F, 2026-11-25)

Written and pushed **before any run**. User's words: "Fix Fluent on Cheng".

## Starting point (existing results)
- Cheng et al. 2017 helical rotor (4 blades, NACA 0018, c 0.10 m, R 0.21 m, H 0.54 m, 70°), TSR 1.46, U 9.12 m/s. Measured Cp **0.105**.
- First mesh (8 mm blade, smooth-transition layers, 784,610 cells, 2° steps): Cp −0.108. Blade y+ median 10.9 (5th–95th percentile 3.0–29.2), i.e. in the buffer layer.
- Mesh B (6 mm blade, uniform first height 1.0 mm aimed at wall-function y+ ≈ 30, 6 layers; GPU solver, 2° steps, 15 iterations per step, no residual stop): settled Cp **−0.117** (revolutions 5–7).
- So a finer blade surface plus a wall-function first height moved Cp by only −0.009. The y+ on mesh B was never measured.
- Sign and geometry were checked (`geometry/sign_check`): no sign error.

## Step F1: y+ on mesh B (diagnostic, no gate)
- `aero/fluent3d_diag.py` on the settled mesh-B GPU state (`runs/chengB6_tsr1.46_gpu/latest.cas.h5`). Report blade y+ mean, median, 5th/95th percentiles and the fraction below 30.

## Step F2: time step and inner iterations
- **Start:** the settled mesh-B GPU state (revolution 7), read with its data, never overwritten.
- **Change only:** time step 1° of rotation instead of 2°, and 30 iterations per step instead of 15 (residual stop off, as before). Same mesh, physics, boundary conditions and solver.
- **Run:** 2 revolutions. The Cp of the second revolution is the F2 value (the first absorbs the switch).
- **Rule (fixed now):**
  - If |Cp_F2 − (−0.117)| ≥ 0.04: the time step and iterations are a major cause. Next step: continue at 1° to the settle rule (cap 6 revolutions), then one revolution at 0.5° to check that the step is converged.
  - If |Cp_F2 − (−0.117)| < 0.04: the time step and iterations are ruled out as the main cause. Next step (F3, written up before it runs): a turbulence-model sensitivity check (transition model) from the same state, labelled a sensitivity because the mesh is not built for it (that needs y+ ≈ 1).
- **Validation gate (unchanged from the original plan):** |Cp − 0.105| ≤ 0.04. A pass here would be "passes after a post-hoc change of numerics", never a blind pass.

## Cost (estimate)
- The 2° / 15-iteration revolution took 0.21 h (measured). 1° / 30 iterations is about 4× the work: about 0.85 h per revolution, about 1.7 h for F2, plus F1 (minutes).

## Scope
- One rotor, one TSR. A pass means Fluent in this set-up can reproduce one measured helical rotor at one operating point. It does not validate our designs' absolute numbers by itself.
