# Preregistration: QBlade polar routes vs a measured small H-rotor (second benchmark)

Written and pushed **before any run**. This is the companion to `../cheng_helical/PREREGISTRATION.md`: same routes and same settings, on a second rotor, so the verdict does not rest on one rotor.

## Reference
`references/aero/weber_hdarrieus/measured_cp.json` (Venkatraman et al. 2023, Fig. 27, CC BY 4.0; experiment by Weber et al.):
- 3-blade straight NACA 0018 rotor with end plates; R = 0.10 m, H = 0.20 m, c = 0.05 m.
- Nc/(2R) = 0.75 and c/R = 0.5.
- U = 21.28 m/s. Blade Re = ωRc/ν, about 1.1e5 at TSR 1.5.
- The measured curve covers TSR 0.41–1.66, with a peak of 0.222 at TSR 1.46.

## Model (fixed)
- **Settings as in the Cheng benchmark:** QBlade LLFVW + OYE, 2-point correction on, 5° step, 24 revolutions, last-3-revolution Cp, 20 panels, RTX 3060.
- **Geometry:** straight blades from 0 to 0.20 m (11 stations), chord 0.05 m, radius 0.10 m, twist 0, pitch axis 0.25c. **No end plates:** QBlade's blade tips are free, so tip losses will be larger than in the experiment. This bias is declared in advance and makes the model *pessimistic*.
- **Inflow:** U = 21.28 m/s, ρ = 1.225, ν = 1.49e-5 (as stated by the authors).
- **TSR:** 0.50, 0.75, 1.00, 1.25, 1.50, 1.75 and 2.00.
- **Polar routes:** identical files to the Cheng benchmark (`../cheng_helical/polars/`): X (XFOIL), H (hybrid with Sheldahl 0018 stall) and S (Sheldahl 0018 tables).

## Gates (per route)
- **W0:** every point is periodic (≤ 0.01).
- **W1 peak location:** the model's best TSR among the seven lies in [1.25, 1.75].
- **W2 peak level:** |Cp*model − 0.222| ≤ 0.04.
- **W3 curve:** RMS over TSR 0.50–1.50 (five points) ≤ 0.04.
- **A route passes** if W0–W3 all pass.

## Combined verdict with the Cheng benchmark (fixed)
- **A route is "qualified for low-Re, high-solidity rotors"** only if it passes **both** benchmarks.
- If routes pass one benchmark and fail the other, there is no qualification, and the pattern is reported.
- Limits:
  - the curve was digitised from a raster (±0.003);
  - the experimental uncertainty is not known;
  - the source is inconsistent about whether the experiment is Becker & Weber 2005 or Weber et al. 2015;
  - no blockage information is given;
  - straight blades only (the helical case is the Cheng benchmark).
