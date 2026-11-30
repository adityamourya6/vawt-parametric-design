# Preregistration: QBlade polar routes vs a measured helical rotor at chord Re 6e4

Written and pushed **before any run**. This is Phase 1, step 2 of `plans/ASSUMPTION_REGISTER.md`. It tests assumptions R3, P1, P2 and P4 in the regime closest to our design that has published measurements.

## Reference
`references/aero/cheng2017_helical/measured_cp.json`: Cheng et al. 2017 (CC BY 4.0), experiment by Heo et al. 2016.
- Rotor: 4-blade helical, NACA 0018, c = 0.10 m, R = 0.21 m, H = 0.54 m, 70° helical phase change. Nc/(2R) = 0.95; ours is about 1.1.
- Six measured points, TSR 0.90–2.30. The peak is Cp 0.120 at TSR 1.80.

## Model (fixed)
- **QBlade CE 2.0.9.7, LLFVW + OYE.** The settings are the ones that passed the UNH-RVAT check: 2-point flow-curvature correction **on** (these are true straight-chord blades), 5° step, 24 revolutions, Cp from the last 3 revolutions. 20 spanwise panels.
- **Geometry:** the CFD-scale rotor from Table 1. 21 stations with height 0–0.54 m and circumferential angle linear from 0° to 70°. Chord 0.10 m, radius 0.21 m, twist 0, pitch axis at 0.25c. Blade-only: no shaft or struts.
- **Inflow:** chord Re = 60,800 is interpreted as U∞·c/ν, so **U∞ = 60,800 × 1.5e-5 / 0.10 = 9.12 m/s**. The paper does not define it explicitly, and this is stated as an interpretation.
- **TSR:** the six measured values (0.90, 1.14, 1.25, 1.46, 1.80, 2.30). Cp area is D·H, as in the paper.
- **Polar routes,** all for NACA 0018:
  - **X:** XFOIL with the project recipe (`polar_table`, Ncrit 9) plus the Viterna 360° extension (CDmax 2.0), at Re 3e4, 6e4, 1e5, 2e5 and 3.6e5. Analytic NACA 0018.
  - **H:** hybrid. XFOIL attached flow, with stall and post-stall from Sheldahl NACA 0018 (CACTUS archive). This is the project's "realistic" route, but with matched thickness.
  - **S:** Sheldahl NACA 0018 tables directly over 360°, at 2e4, 4e4, 8e4, 1.6e5 and 3.6e5.
- **Device:** RTX 3060, which agrees with the AMD iGPU to 1e-6.

## Gates (per route)
- **B0 numerics:** every point is periodic (last-3 vs previous-3 revolution change ≤ 0.01). Points reaching the circulation cap are reported.
- **B1 peak location:** the TSR of the model's maximum Cp among the six TSRs lies within one measured point of 1.80, i.e. at 1.46, 1.80 or 2.30.
- **B2 peak level:** |Cp*model − 0.120| ≤ 0.04.
- **B3 curve:** RMS over the six points ≤ 0.04.
- **A route passes** if B0–B3 all pass.

## Interpretation (fixed in advance)
- The measurement includes shaft and support losses and an assumed 0.9 conversion efficiency, while QBlade is blade-only. **A passing route is therefore expected to sit slightly *above* the measurements.** A model below the measurements is a strong sign of pessimism.
- **If H fails low while X or S passes,** the project's "realistic" route is falsified in our regime, and the what-if conclusions must be redone with the passing route.
- **If every route fails,** QBlade with existing polars is not qualified, and Phase 1 step 3 (transition-CFD polars) follows.
- **Limits:**
  - one rotor;
  - values read from a figure (precise to about ±0.0005, but the experimental uncertainty is not stated);
  - the experimental model is a 2.6:1 scale with matched Re, whose exact dimensions are not given;
  - the Re definition is interpreted;
  - blockage correction is not stated.
  
  **A pass qualifies the route only for this class of rotor (helical, Nc/2R ≈ 1, Re ≈ 6e4), not for our sections or our geometry in general.**
