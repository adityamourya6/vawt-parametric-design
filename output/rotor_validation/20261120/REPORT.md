# Rotor-level check of the straight DMS against measured UNH-RVAT performance

Date: 2026-11-20. Branch: `experiment/rotor-evaluator-validation`.
Reproduce with `python -m aero.rvat_validation`, which takes about 5 minutes and writes `results.json` and `comparison.png`.

## Question

The E387 section CFD work cannot release coefficients, so it cannot tell us whether the evaluator chain is good enough to rank designs. This study asks a more direct question. If the existing development DMS (`aero/dms.py`) is fed a published full-angle polar, does it reproduce a **measured whole-rotor Cp–TSR curve**? Nothing is tuned to the measurements.

## Inputs

- **Measurements:** UNH-RVAT Reynolds-dependence tow-tank experiment. Bachant & Wosnik (2016), *Energies* 9(2):73, https://doi.org/10.3390/en9020073. Data: https://github.com/UNH-CORE/RVAT-Re-dep, CC BY 4.0, pinned to commit `bd4d31b`. The processed files are copied unchanged under `references/aero/unh_rvat_re_dep/` with SHA-256 hashes in `manifest.json`. Five tow speeds are used, 0.4 to 1.2 m/s, with 31 points each, of which 25 have TSR ≥ 0.65. Each point carries the authors' expanded uncertainty.
- **Rotor:** D = H = 1 m, 3 straight NACA 0020 blades, c = 0.14 m, so Nc/R = 0.84 (high solidity).
- **Measured Cp definition:** upstream code (`pyrvatrd/processing.py`) uses `cp = power / (0.5 rho A U^3)` with A = D·H and tare torque added. The DMS area 2RH is the same 1 m², and water is taken as rho = 1000 and nu = 1e-6, matching that code. Strut and shaft hydrodynamic losses are inside the measurement but not in the blade-only DMS. That makes blade-only DMS **expected to over-predict**.
- **Polar:** the existing QBlade-exported NACA 0021 multi-Re full-angle polar, `output/qblade_reference/20261111/vendor_export/Polars/NACA_0021_MultiRePolar.plr`, with log-Re interpolation. The blades are 0020, a 1%-chord thickness mismatch that is declared here and not corrected.
- **Solver:** the unchanged `straight_dms` with 36 streamtubes and loading factor 1. All three existing momentum closures were run.
- **Missing upstream data:** 12 of the 0.4 m/s rows have a missing upstream mean tow speed. For those, the nominal 0.4 m/s is used only to set the Reynolds number. They are flagged `nominal_missing_upstream` in the results.

## Result

![comparison](comparison.png)

| Tow speed (m/s) | Converged points / 25 (default closure) | Measured peak Cp (TSR) | DMS Cp at that TSR | RMS error over converged points |
| ---: | ---: | ---: | ---: | ---: |
| 0.4 | 0 | 0.197 (1.9) | none | – |
| 0.6 | 1 | 0.237 (2.0) | none | 0.229 |
| 0.8 | 4 | 0.254 (1.8) | none | 0.184 |
| 1.0 | 5 | 0.262 (1.9) | 0.070 | 0.158 |
| 1.2 | 6 | 0.269 (1.9) | 0.102 | 0.145 |

The other two closures give the same picture; full values are in `results.json`.

1. **Coverage fails.** At most 7 of 25 points per speed produce a Cp. None do at 0.4 m/s, and nothing below TSR 1.7 converges at any speed. Most failures are an upstream cell near θ ≈ 180° with no momentum root (156 of 327 first failures). The next largest groups are polar-table Reynolds underflow near θ ≈ 180° (63) and downstream cells near θ ≈ 30–60° with no root (58).
2. **Accuracy fails where it converges.** At the measured peak the DMS gives Cp 0.07–0.10 against 0.26–0.27, roughly 3–4× too low. This happens even though the blade-only model omits strut losses, which should push it *above* the measurement. The predicted curve also has the wrong shape: Cp rises monotonically with TSR where the measurement peaks at TSR ≈ 1.9.
3. **The result depends on resolution.** At the TSR 1.9 peak, 18 and 36 streamtubes give 0.0667 and 0.0696. With 54 and 72 streamtubes there is no solution: an upstream edge cell near θ ≈ 178° fails.

## Interpretation and decision consequence

The current DMS is **not qualified** for rotors of this solidity. The project's helical blades are more solid still. Accepted-section horizontal chords are about 0.098 m at R ≈ 0.13 m with three blades, giving Nc/R ≈ 2. The current DMS should therefore not rank actual designs, and the evaluator scope in `plans/CURRENT_PROJECT_STATUS.md` should not assume DMS mean-power qualification is reachable without model changes.

Likely contributors, which this study does not separately establish:
- static polars with no dynamic stall, given upstream angles of attack up to about 28° at TSR 1.9;
- momentum theory at high induction for high solidity;
- no flow-curvature correction;
- the strict solver's refusal to release Cp when edge cells (θ near 0° or 180°, vanishing projected area) lack a root.

The DMS was previously shown to match QBlade's own DMS on a straight NACA 0021 fixture (`output/qblade_compatibility`). That establishes implementation consistency, not model adequacy. Running QBlade's DMS directly on this rotor would confirm independently that the gap is in the model and not in this code.

## Scope

- This is a blade-only model compared with a measured whole-rotor result in water, with an 0021 polar standing in for 0020 blades and no blockage or tank corrections.
- No parameter was fitted.
- It does not validate or invalidate any CFD route, and it makes no claim about the helical CAD rotor beyond the solidity argument above.
- CAD, the accepted geometry baseline, solver defaults and the E387 work are unchanged.

## Recommended next step

Test, against this same dataset and without tuning, an evaluator that handles high solidity and unsteady blade loading. Two routes are available:

- **(a)** A free-vortex or lifting-line method with dynamic stall, for example QBlade's LLFVW. QBlade is already installed and was used before.
- **(b)** DMS with a Leishman–Beddoes or Gormont dynamic-stall model and flow-curvature correction, plus an edge-cell treatment.

Route (a) is likely the more reliable for Nc/R ≈ 2. The acceptance target should be set before that run, for example peak Cp within the measured uncertainty band plus a declared allowance for strut losses, and the correct peak TSR.
