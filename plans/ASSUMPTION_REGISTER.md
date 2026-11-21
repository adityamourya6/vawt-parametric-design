# Assumption register and plan (2026-11-21)

Purpose: list every assumption and approximation the evaluation chain rests on, grade its scientific backing and its impact on the design decision, and order the remaining work by **weak backing × high impact**.

## Grading
- **Backing**
  - **A:** validated against measurements in *our* regime: small helical rotor, c/R ≈ 0.8, blade Re 3e4–2e5.
  - **B:** validated against measurements in a *nearby* regime, or an established method used inside its known range.
  - **C:** physically reasoned or literature-supported, but untested for our case.
  - **D:** contradicted by evidence, or known to be biased in our regime.
- **Impact:** **H** = can change the design decision or the sign of Cp; **M** = changes values but probably not the decision; **L** = minor.
- **Evidence:** `[ours]` is our archived result (path given); `[lit]` is a published source (cited); `[est]` is an unverified estimate.

## 1. Geometry and kinematics
| # | Assumption | Backing | Impact | Evidence |
| --- | --- | --- | --- | --- |
| G1 | QBlade places the helical blades as in the CAD (radius, phase, twist) | **A** | H | `[ours]` ≤ 0.33 mm, ≤ 0.42° (`output/helical_qblade/20261120/geometry_check/REPORT.md`) |
| G2 | The sections are conformally wrapped. Unwrapping (r, φ) → (r₀φ, r₀ ln(r/r₀)) gives the aerodynamically equivalent straight foil (the flow-curvature / "virtual camber" idea) | **C** | **H** | `[ours]` geometry (`PREREGISTRATION_A.md`). The virtual-camber effect is experimentally supported for NACA 0018 by Bianchini et al. 2015 (GT2015-42284, cited in Rogowski 2025). Our specific mapping is not validated. |
| G3 | QBlade's 2-point curvature correction is off for unwrapped polars, since unwrapping already accounts for curvature | **C** | M | Reasoned. Untested. |
| G4 | Blade-only power: no struts, shaft or hub | **D** (known optimistic) | **H** | `[lit]` Struts cut Cp by 15–55% (12 kW-class rotors, CFD; e.g. [Shubham et al. 2024](https://iris.polito.it/bitstream/11583/2984849/1/shubham-et-al-2024-effect-of-struts-and-central-tower-on-aerodynamics-and-aeroacoustics-of-vertical-axis-wind-turbines_compresso.pdf)). Cylindrical struts gave negative efficiency in Bachant et al.'s tests. A shaft in the subcritical regime causes large losses on small rotors ([KU Leuven](https://lirias.kuleuven.be/retrieve/462864)). |
| G5 | Uniform, steady, non-turbulent inflow | **C** | H | Idealised. Real low-height and urban sites are turbulent ([Calautit & Johnstone 2023 review](https://strathprints.strath.ac.uk/87000/1/Calautit_Johnstone_ECMX_2023_State_of_the_art_review_of_micro_to_small_scale_wind_energy_harvesting_technologies_for_building_integration.pdf)). Turbulence also changes low-Re transition (see P1). |

## 2. Section aerodynamics (polars)
| # | Assumption | Backing | Impact | Evidence |
| --- | --- | --- | --- | --- |
| P1 | XFOIL (Ncrit 9) gives usable attached-flow polars at Re 3e4–2e5 | **D** below 1e5; **B** at 1–1.6e5 | **H** | `[ours]` vs measured NACA 0018 (Rogowski et al. 2025, CC BY 4.0): Clmax over-predicted about 2× at 5e4, about 0.1–0.3 high at 8e4–1e5, within 0.01 at 1.6e5. Cd₀ about 60% high at 1.6e5 (`output/profile_polars/20261120/low_re_measured_check/`) |
| P2 | Sheldahl & Klimas (1981) stall and post-stall data represent our sections | **D** | **H** | `[lit]` Rogowski 2025: Sheldahl low-Re data "differ significantly" from modern measurements. `[ours]` The hybrid stalls 3–5° early against measurements at 1e5–1.6e5. The data are for NACA 0021/0015, while our sections are 11–16% thick. |
| P3 | Viterna–Corrigan 360° extension, CDmax = 2.0 | **C** | M | Empirical and widely used. `[ours]` CDmax 1.5 vs 2.0 changed 2D Cp by ≤ 0.02. |
| P4 | Static polars plus the OYE dynamic-stall model (default constants) capture the unsteady stall | **B** for straight c/R 0.28; **C** for ours | **H** | `[ours]` Passed the UNH-RVAT check (0.6 m/s pass; 1.0 m/s preregistered periodicity fail, post-hoc pass). Unvalidated at Re < 1e5 and for deep stall at TSR 1–2. |
| P5 | Measured low-Re reference (Rogowski 2025) represents rotor-blade behaviour | **C** | H | Turbulence intensity < 0.1%, static, 2D. A rotor blade sees more turbulence, so the measurement is probably a pessimistic bound `[est]`. It is NACA 0018, thicker than our sections. Only values stated in the text were used. |

## 3. Rotor model
| # | Assumption | Backing | Impact | Evidence |
| --- | --- | --- | --- | --- |
| R1 | QBlade LLFVW predicts rotor Cp | **B** (straight, c/R 0.28, Re about 2e5, one rotor); **C** for ours | **H** | `[ours]` UNH-RVAT peak 0.30 vs measured 0.26, at the right TSR |
| R2 | QBlade is adequate at c/R ≈ 0.8 | **D/C** (inconclusive) | **H** | `[ours]` vs SU2: D = +0.05 / −0.15 / −0.33 at TSR 1 / 1.5 / 2. The SU2 study was inconclusive on numerics (`output/su2_rotor2d/20261120/REPORT.md`). |
| R3 | **QBlade with the hybrid polar is a "realistic" prediction for this design (Cp < 0)** | **D (contradicted)** | **H** | `[lit]` Measured small high-solidity rotors produce useful power at low TSR: a helical 100 W rotor (σ = 0.3) reached Cp about 0.16 at TSR about 1.1 ([Energies 11(6):1517, 2018](https://doi.org/10.3390/en11061517)), and a small high-solidity H-rotor about 0.3 at TSR about 1.6 ([Tullis et al., "Performance Testing of a Small Vertical-Axis Wind Turbine"](https://www.researchgate.net/publication/265987114_Performance_Testing_of_a_Small_Vertical-Axis_Wind_Turbine)). Neither is our geometry (σ ≈ 1.1 is higher), but both contradict "high solidity at low TSR gives no power". Most likely cause: P2 and P4. |
| R4 | DMS is unusable at our solidity | **B** | M | `[ours]` Fails UNH-RVAT. `[lit]` DMST is inapplicable to highly loaded, high-solidity rotors; AC is generally more accurate at similar cost ([Ning 2016, WES](https://wes.copernicus.org/articles/1/327/2016/wes-1-327-2016.pdf); [Ayati et al. 2019, WES](https://wes.copernicus.org/articles/4/653/2019/)) |
| R5 | Cp settles within 24 revolutions, and the 3-revolution windows are representative | **B** | L | `[ours]` 80/80 runs settled; median 7, worst 20 revolutions |
| R6 | Blade Re ≈ TSR·U·c/ν | **C** | M | It ignores induction and the azimuthal variation of relative speed. Indicative only. |

## 4. CFD reference
| # | Assumption | Backing | Impact | Evidence |
| --- | --- | --- | --- | --- |
| C1 | SU2 2D fully turbulent SA URANS at Re 3.6e5 is a reference for QBlade | **C** | H | Fully turbulent RANS misses laminar separation bubbles, which dominate at Re ≤ 1e5 (P1). `[ours]` The inner-iteration bias is −0.033; mesh and time step pass. |
| C2 | Fluent with transition SST would be a better final reference | **C** | H | `[lit]` Transition SST captured the drag rise better than XFOIL but under-predicted lift on NACA 0018 at 1.6e5 (Rogowski 2025). Unvalidated by us. The student licence is capped at roughly 512k cells (community-reported, [Ansys forum](https://innovationspace.ansys.com/forum/forums/topic/limitations-to-student-license); no official page found). |

## 5. Operating conditions and scope
| # | Assumption | Backing | Impact | Evidence |
| --- | --- | --- | --- | --- |
| O1 | 6 m/s design wind, 4–10 m/s range | Approved choice, not site data | **H** | `[lit]` Urban wind is often below about 4 m/s, and models over-predict it: 16 of 25 Warwick trial sites measured over 40% below the model ([Wind Energy 2013, White Rose eprint 82923](https://eprints.whiterose.ac.uk/82923/1/WE_2013.pdf)). One rooftop VAWT design targeted 6.5 m/s annual average ([WINDUR, CORDIS](https://cordis.europa.eu/project/id/605067/reporting)). No published rated speeds for comparable micro VAWTs were found. |
| O2 | Statements made in chat that are not supported | **D** (withdrawn) | — | "Efficient rotors need TSR 3–5" overstates the case: the literature shows a trade-off, with high solidity → low optimal TSR ([review, Sustainability 2025](https://doi.org/10.3390/su17177878)). "Blades see 30–42° angle of attack" ignores induction `[est]`. "13 W at 10 m/s" used an assumed Cp. |
| O3 | What-if geometries (solidity, size, combined) | **C** | M | Hypothetical, with no CAD checks. The helix inclination changes in the solidity and combined variants. |

## Summary: where the evidence is weak and matters most
1. **The evaluator in our regime** (R3, P2, P4, P1, R2): its "realistic" route is contradicted by measured small rotors. **Every design-space conclusion so far rests on it.** The what-if conclusions ("no power at any size") are therefore *unreliable*, not established.
2. **Blade-only Cp** (G4): systematically optimistic. Struts and shaft must be modelled or bounded before quoting performance.
3. **Section equivalence** (G2): plausible and literature-supported, but our mapping is unvalidated.
4. **Inflow and site** (O1, G5): the design wind is an approved choice without site data. Turbulence affects both the transition physics and the energy yield.

## Plan (ordered by weak backing × high impact)
**Phase 1: qualify the evaluator *in our regime* (blocks everything else)**
1. **Find measured Cp–TSR data for rotors closest to ours:** small, σ ≈ 0.5–1.2, blade Re 5e4–2e5, helical if possible. Archive it with hashes and preregister acceptance gates, as was done for UNH-RVAT. Candidates:
   - the helical 100 W rotor ([Energies 11(6):1517](https://doi.org/10.3390/en11061517));
   - the small high-solidity H-rotor ([Tullis et al.](https://www.researchgate.net/publication/265987114_Performance_Testing_of_a_Small_Vertical-Axis_Wind_Turbine));
   - [Howell et al. 2010](https://www.researchgate.net/publication/222668746_Wind_Tunnel_and_Numerical_Study_of_a_Small_Vertical_Axis_Wind_Turbine).
   
   The usable data depends on what each paper publishes; tables are preferred over digitised plots.
2. **Run QBlade on those rotors with each polar route** (XFOIL-only, hybrid, and a measured-data route), and adopt the route that passes. If none passes, the polar data must be rebuilt (step 3).
3. **If needed, rebuild polars from transition CFD** (Fluent transition SST or SU2 LM), validated first against Rogowski 2025 at Re 5e4–1.6e5.

**Phase 2: decide the design space on qualified evidence**

4. Rerun the size, solidity and combined what-ifs with the qualified evaluator. Preregister the decision criterion, for example the smallest change from the approved bounds that reaches a stated Cp target.
5. The user decides the bounds, design wind and size, using the results and the site/scope constraints (O1).

**Phase 3: optimisation (multi-fidelity)**

6. QBlade with the qualified route for hundreds of runs (about 12 revolutions with a settle check). A GP discrepancy correction δ(x) is trained on 10–20 CFD points and checked by cross-validation.
7. A strut and shaft loss model, or explicit strut geometry in QBlade, before any performance claim.

**Phase 4: confirmation**

8. Validated CFD on the top 3–5 designs, plus a report stating the actual validation scope.

## Status of results already reported
- The **what-if studies** (solidity, size, combined) remain archived as information. Their conclusions are now marked **provisional**, pending Phase 1, because R3 is contradicted.
- The **ordering-test SU2 runs** continue, as information only.
