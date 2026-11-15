# E387 benchmark setup audit

## Decision

The current case is a useful SU2 tutorial reproduction and transition-solver diagnostic. It is **not yet a matched or validated reproduction of the NASA Langley E387 experiment**. Do not use its force coefficients to build design polars or rank VAWT candidates.

## Conditions and nearby measured point

The current input is `Re=200,000`, `Mach=0.06`, `AOA=2.00 deg`, and `T=288.15 K`. NASA TM 4062 Table B1 has an ascending-angle measurement at `Re=200,000`, `Mach=0.06`, total pressure 15 psi, and `alpha=2.04 deg`: `CL=0.574`, `CD=0.0118`, `CM=-0.0794`. The preserved transcription is in `references/aero/e387_nasa_tm4062/experimental_near_2deg.csv`; its source and data hashes were checked during this audit. It contains three measured rows only and applies no interpolation.

The current SU2 mesh airfoil boundary has an X extent of about `0.994044` mesh units, while the configuration uses `REYNOLDS_LENGTH=1.0`. This axis-aligned extent does not establish aerodynamic chord, chord orientation, or a Reynolds-number error. Recover the leading edge, trailing-edge midpoint, geometric chord and intended mesh scaling before drawing that conclusion. The mesh contains 146,672 2D volume elements, 147,496 nodes, 824 airfoil boundary segments, and 824 farfield segments; its farfield coordinate extent is about 50 mesh units from the section.

The latest continued diagnostic's final 100-sample means are `CL=0.607981`, `CD=0.0107052`, and `CMz=+0.0786256`. Relative to the closest NASA row, that is about +5.9% in lift, -9.3% in drag, and a 1.0% difference in moment magnitude. NASA's moment is negative while SU2's `CMz` is positive, so the moment sign/axis convention must be reconciled before comparison. These are **diagnostic differences only**: the CFD history failed its declared residual and force-stationarity screens, and the incidence differs by 0.04 degrees.

## Setup differences that matter

| Item | Current SU2 case | NASA / SU2 V&V evidence | Status |
|---|---|---|---|
| Reynolds, Mach, temperature | 200,000; 0.06; 288.15 K | NASA Table B1 includes Re 200,000 and Mach 0.06; the measured point is at total pressure 15 psi | Nominal Re/Mach match; incidence is 2.00 vs 2.04 deg. Geometric chord and scaling require verification |
| Freestream turbulence | `FREESTREAM_TURBULENCEINTENSITY=0.001` | SU2's transition guide defines this input as a fraction, so 0.001 means 0.1%. NASA's report gives about 0.06% at 15 psi; a later NASA-authored review summarizes 0.05% at Re 200,000 | Current specified turbulence is about 1.7 to 2 times higher. For SST-LM, near-body turbulence also depends on freestream decay and the viscosity ratio |
| Turbulent-to-laminar viscosity ratio | Not specified; SU2 default is 10 | SU2's E387 V&V table reports 1.0 | Needs reconciliation against the exact V&V input/version before a matched run |
| Turbulence and transition model | SST V1994m with LM | Official SU2 E387 tutorial uses this SST variant; SU2's V&V collection reports both SA/SST configurations and notes variant sensitivity at higher incidence | Reproduction of the tutorial is established; equivalence to the published validation setup is not |
| Gradient and flux schemes | Green-Gauss; ROE; scalar-upwind turbulence with MUSCL | SU2's V&V page lists weighted least squares for gradients, ROE/L2ROE for flow, and upwind for turbulence | Gradient scheme differs; scheme effects have not been separated from the other setup differences |
| Section geometry | Official SU2 tutorial mesh; pointwise geometry match not audited | NASA states its stainless-steel test model's trailing edge was thickened from zero to 0.01 in on a 6 in chord (about 0.167% chord) | Compare the mesh contour and trailing-edge treatment with the test model before interpreting coefficient error |
| Wall mesh / mesh sensitivity | Maximum y+ was 0.415 at the 500-iteration probe and 0.351 at the later probe; both states were unconverged | SU2 recommends y+ around 1 or lower for LM, and its E387 V&V page states no mesh-convergence study has been performed for that case | y+ is encouraging but does not qualify the mesh; no grid-independence or transition-location independence evidence exists |
| Experimental data scope | One CFD operating point | NASA Table B1 has a nearby measured point; NASA obtains lift/moment from pressure integration and drag from wake surveys | The local CSV is a three-row near-2-degree extract, not a full polar or direct validation result |

The SU2 V&V web table labels its E387 turbulence-intensity entry as `0.001%`, while the official transition guide explicitly states that the tutorial input `0.001` means `0.1%`. Treat that documentation conflict as unresolved; do not silently choose one interpretation. The guide also explains that SST-LM uses local turbulence intensity derived from `k`, and that the farfield viscosity ratio controls decay toward the airfoil.

## Reference and source checks

- NASA's original report specifies a finite trailing edge: thickened from zero to 0.01 in; the model chord is 6 in. Its table entry for runs 9/10/13 is the source for the nearest measured point.
- NASA's report gives test-section turbulence increasing from about 0.06% to 0.18% as total pressure decreases from 15 psi to 3 psi. A later NASA-authored review tabulates approximately 0.05% at Re 200,000.
- The official SU2 transition guide says the supplied E387 tutorial uses Re 200,000, Mach 0.06, alpha 2 degrees and turbulence input 0.001, and distinguishes that tutorial configuration from a validation claim.
- The SU2 V&V E387 page lists a viscosity ratio of 1.0 and explicitly says no E387 mesh-convergence study has been performed.

## Required next sequence

1. Freeze the comparison target: NASA Table B1, runs 9/10/13, total pressure 15 psi, Re 200,000, Mach 0.06, alpha 2.04 degrees.
2. Compare the tutorial mesh's normalized airfoil coordinates and trailing-edge treatment with the NASA test-model geometry. Set one consistent chord and Reynolds-length convention.
3. Resolve the turbulence-intensity and viscosity-ratio discrepancy from the exact SU2 8.6 tutorial and V&V inputs. Preserve both the tutorial reproduction and any experimentally matched case as separate configurations.
4. Diagnose numerical convergence on the frozen tutorial case separately from experimental matching. Verify repeatability/restart effects before selecting one numerical hypothesis. A converged baseline is the desired outcome of that investigation, not a prerequisite that prevents investigating the stall. Then assess mesh and farfield sensitivity and transition location, force stability, and normalized mass balance.
5. Compare converged coefficients using the NASA measurement uncertainty and the declared moment sign convention. Only then decide whether this model is suitable for generating E387 polar data.

## Limits

This report audits saved configurations, mesh metadata, wall probes, and the preserved NASA transcription. It ran no CFD and does not establish mesh independence, transition-model accuracy, experimental agreement, or VAWT performance.

## References

- McGhee, R. J., Jones, G. S., and Jouty, R. (1988), [NASA TM 4062: Experimental Results for the Eppler 387 Airfoil at Low Reynolds Numbers in the Langley Low-Turbulence Pressure Tunnel](https://ntrs.nasa.gov/citations/19890001471).
- Koning et al., [On Improved Understanding of Airfoil Performance Evaluation Methods at Low Reynolds Numbers](https://rotorcraft.arc.nasa.gov/Publications/files/1.c037023.pdf), turbulence-level summary for E387 test facilities.
- SU2, [Setup Guide: Laminar-Turbulent Transition](https://su2code.github.io/docs_v7/Setup-Guide-Transition/).
- SU2, [Langtry and Menter transition model V&V collection](https://su2code.github.io/vandv/LM_transition/).
