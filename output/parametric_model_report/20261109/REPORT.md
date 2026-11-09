# How the parametric blade is defined, generated and checked

**Subsequent recovery:** the [direct G1 surface method now passes the tested default/C03 pair](../../direct_surface_studies/directg1repeat1109/VERIFICATION.md). The report below preserves the earlier nine-section experiment and the failures that led to that correction.

2026-11-09 · Experimental intermediate-section branch

## Result and purpose

The same default inputs and ten frozen sampled designs now all build as native SolidWorks blade solids with the nine-section method, including C03–C06. **None is promoted as a verified replacement:** the new finished-body checks reject their fidelity to the explicit intended surface. Native creation and accurate parametric realization are separate requirements. The historical verified default part, bounds, fixed envelope and prior study remain preserved. At identical default inputs, native blade volume changes from 399,257.470 mm^3 to 435,735.128 mm^3 (approximately +9.14%); the new surface is therefore materially different and is not a baseline reproduction.

The purpose of this model is to turn six independent design choices into reproducible section curves, a prescribed twist distribution, an intended blade skin and a native CAD candidate. The intent is geometric, not an aerodynamic optimization or physical performance claim.

## Inputs versus dependent geometry

| Input | Equation and intended shape effect | What remains fixed |
|---|---|---|
| Guide radius R, 110–130 mm | G(s)=[R cos(theta), Hs, R sin(theta)]; moves the sharp corner around the shaft | H=410 mm, upper phase 75 degrees |
| Total twist Phi, 90–150 degrees | theta(0)-theta(1)=Phi; rotates the bottom relative to the top | Top angle |
| Distribution a, -0.4–0.4 | theta(s)=75+Phi[1-s-a s(1-s)]; redistributes rotation along height | Both endpoint angles at fixed Phi |
| Chord scale lambda, 0.8–1.2 | q'=lambda[dd^T+k_t nn^T]q; changes overall section size | Sharp anchor q=0 |
| Thickness multiplier k_t, 0.8–1.2 | Same affine equation; scales normal distance from the fixed chord | Chordwise coordinates at fixed lambda; camber scales too |
| Blade count N, 2/3/4 | phase_j=360j/N; repeats blades equally around Y | Isolated blade shape |

The outer-radius limit **137.9674914715258 mm** is a constraint on the whole model, not a synonym for guide radius R. A valid input combination can still exceed it. The nine section locations, spline coefficients, guide nodes and pitches are dependent quantities, not extra optimization variables.

![One-parameter section and radius changes](figures/01_shape_controls.png)

![Twist laws and blade phase](figures/02_twist_and_count.png)

## 1. Recover the actual source outlines

Three distinct section outlines come from preserved native CAD: bottom Sketch9 at s=0, middle Sketch7 at s=0.5, and top Sketch4 at s=1. Each has two recovered circular arcs and a cubic joining spline. Their coefficient files—not only nominal radii—define the source shape. This is not a generic NACA section.

A rational spline segment is

$$q_i(u)=\frac{\sum_k B_{k,p}(u)w_k P_k}{\sum_k B_{k,p}(u)w_k},\quad 0\leq u\leq1.$$

Here P_k controls the outline, w_k permits exact conic representation, and B is the B-spline basis defined by degree and knots. Circular arcs are converted exactly to rational quadratic segments when deformation is needed. The joining curve is cubic.

## 2. Apply chord and thickness controls

For each recovered profile, d points from its sharp corner to the farthest baseline boundary point, and n is perpendicular to d in the profile plane:

$$q_i'=\lambda[(q_i\cdot d_i)d_i+k_t(q_i\cdot n_i)n_i].$$

The sharp corner stays at zero. Lambda scales both directions; k_t additionally scales thickness and camber normal to the fixed chord. Positive lambda and k_t make this map invertible, but do not guarantee that the subsequent native loft succeeds.

## 3. Establish matching curve directions before interpolation

All first arcs run from the sharp corner to the first arc/join junction; all second arcs run from the sharp corner to the second junction. The top joining spline was stored in the opposite direction to its bottom and middle counterparts. We reverse its poles, weights and knot direction so every joining spline runs from the first junction to the second. **This changes parameterization, not its boundary shape.** Without this step, interpolating equal parameter values can connect opposite ends and produce invalid intermediate outlines.

The early November 9 pilots are retained as failures. A suspected clustered-knot issue was investigated, but the final method uses no fitted knot-removal approximation: direction alignment eliminates the problematic interpolation. This discovery explains the intermediate-generator defect; it does not alone prove the cause of every historical native solver failure.

## 4. Define the intended intermediate section shape

The original generator constrained three sections and a guide, leaving SolidWorks to choose the intermediate skin. The experiment adds an explicit intended shape between sections. It is an experimental geometric definition, **not proof of identity with the historical loft**.

First elevate homogeneous quadratic arc coefficients to cubic exactly, then insert knots until each corresponding segment family uses the same cubic basis. Write its homogeneous poles as h=(wx, wy, w). For adjacent reference planes s_i and s_(i+1), define

$$t=\frac{s-s_i}{s_{i+1}-s_i},\qquad b(t)=3t^2-2t^3,$$

$$h_k(s)=[1-b(t)]h_{i,k}+b(t)h_{i+1,k},$$

$$q(s,u)=\frac{\sum_k B_{k,3}(u)h_{k,xy}(s)}{\sum_k B_{k,3}(u)h_{k,w}(s)}.$$

This preserves the three original outlines, uses positive rational weights and gives zero section-shape slope at each reference plane. It controls the progression of the cross-section; the separate twist equation still supplies rotation along height. Zero section-shape slope does not mean zero blade twist. Position and first derivative are continuous at the middle plane; second-derivative continuity is not promised by this piecewise smoothstep law.

Nine native sections are placed at s=j/8, j=0,...,8. Their poles follow these equations and cannot be adjusted independently. Original three-plane representations are retained exactly. Automated checks compare preserved source curves, matching endpoints and all intermediate native spline inputs.

![Intended default-input surface and source sections](figures/03_intended_surface.png)

## 5. Place each section along the guide

Let theta be converted from degrees to radians inside trigonometric functions:

$$e_r(s)=(\cos\theta,0,\sin\theta),\quad e_t(s)=(-\sin\theta,0,\cos\theta),$$

$$G(s)=R e_r(s)+(0,Hs,0),$$

$$P(s,u)=G(s)+q_r(s,u)e_r(s)+q_t(s,u)e_t(s).$$

This is the complete intended lateral-skin equation. R moves its anchor, q defines its local outline, and theta rotates the outline around the shaft. Height is Y=Hs, so equal s is an actual horizontal section, not a native spline parameter assumption.

The twist slope is

$$\frac{d\theta}{dY}=-\frac{\Phi}{H}[1+a(1-2s)].$$

For a=0, the mean pitch magnitude is 360H/Phi. For nonzero a, local equivalent pitch is 360H/[Phi|1+a(1-2s)|]. Pitch is derived, not a seventh control. The experimental native path consistently uses a 101-node equation-driven spline guide even at a=0; the historical default helix remains preserved in the legacy path.

## 6. Ask SolidWorks to construct a candidate

The pipeline creates nine datum-plane sketches with three exact native spline segments each, checks each input curve, selects profiles in height order, supplies the dependent guide, and requests a guided solid loft. It checks rebuilt body count, native body faults, positive volume, saved artifacts and original landmark connectors.

**The CAD solver still interpolates its own surfaces.** Exact input sketches and a valid solid do not prove that the resulting skin equals P(s,u). This is why the new output is measured rather than automatically accepted.

## 7. Measure the finished body against the equation

For the nine-section study, 4,268 equation-derived positions are queried against native lateral faces: 33 height planes x 3 segments x 33 parameters, plus 1,001 guide points. These include planes between native input sketches. At 3,069 smooth-side locations, intended normals from cross-products of dP/du and dP/ds are compared with native surface normals. The known sharp guide corner is excluded from normal matching.

Experimental acceptance targets are explicit: guide distance <=0.0001 mm; original-profile distance <=0.0000001 mm; remaining skin distance <=0.001 mm; unoriented normal difference <=1 degree. These are numerical verification targets, not manufacturing tolerances or newly approved physical requirements. Failure against them is reported; targets are not relaxed to turn a construction success into an acceptance.

A separate native radial test queries 720 horizontal support directions. If h_max is the maximum directional support and delta=2pi/720, then

$$R_{upper}=h_{max}/\cos(\delta/2)+10^{-6}\ \mathrm{mm}.$$

The supporting-half-plane argument bounds the entire native body radially; it is more than a sampled tip-radius test. Acceptance requires R_upper <= fixed R_max. The distance/normal checks are finite forward samples, not a global bidirectional Hausdorff certificate or a full C1 proof over every patch.

![Measured native fidelity and envelope results](figures/04_native_evaluation.png)

| Case | Native construction | Maximum intended-skin error (mm) | Maximum normal error (deg) | Radius upper (mm) | Experimental decision | Native artifact |
|---|---|---:|---:|---:|---|---|
| base | Built, zero faults | 0.772436 | 25.360 | 134.006803 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109base/reconstructed_blade.SLDPRT) |
| c01 | Built, zero faults | 0.805197 | 24.782 | 132.728707 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c01/reconstructed_blade.SLDPRT) |
| c02 | Built, zero faults | 0.638125 | 20.379 | 126.701318 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c02/reconstructed_blade.SLDPRT) |
| c03 | Built, zero faults | 0.742621 | 35.694 | 121.538305 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c03/reconstructed_blade.SLDPRT) |
| c04 | Built, zero faults | 0.916008 | 36.380 | 134.404632 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c04/reconstructed_blade.SLDPRT) |
| c05 | Built, zero faults | 0.901037 | 33.512 | 126.921255 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c05/reconstructed_blade.SLDPRT) |
| c06 | Built, zero faults | 0.614660 | 29.799 | 115.544203 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c06/reconstructed_blade.SLDPRT) |
| c07 | Built, zero faults | 0.955751 | 20.328 | 140.740662 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c07/reconstructed_blade.SLDPRT) |
| c08 | Built, zero faults | 0.807292 | 20.026 | 127.970512 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c08/reconstructed_blade.SLDPRT) |
| c09 | Built, zero faults | 0.727285 | 23.826 | 133.031288 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c09/reconstructed_blade.SLDPRT) |
| c10 | Built, zero faults | 0.715774 | 27.251 | 135.377769 | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/sectionsc1109c10/reconstructed_blade.SLDPRT) |

The historical C07 envelope rejection remains part of the original study. The new interpolation can yield a different radial extent at identical parameter values, so its independent new envelope result must be read separately. It does not retroactively change the original rejection.

## Dense-section convergence and smoothness checks

C03 was also regenerated with **33 sections**, with the same frozen design inputs. The evaluator increased to 129 height planes so it still checks between native sketches: 13,772 position samples and 11,997 normal samples. It again builds as one zero-fault solid, but maximum skin deviation is **0.419538 mm**, versus **0.742621 mm** with nine sections. Guide deviation remains **0.013129 mm**, original-profile deviation **0.009019 mm**, and maximum normal deviation **23.738 degrees**. It remains rejected. [Dense trial evidence](../../intermediate_section_study/20261109d/evaluation.json).

A separate analytic check found a defect in the experimental interpolation intention itself: homogeneous coefficient blending does **not** preserve tangency between the arc and joining-spline segments. Across 129 sampled height planes, the eleven intended skins have maximum side-join tangent mismatches of **7.174 to 9.750 degrees**; the default-input case reaches **8.552 degrees**. This is a mathematical smoothness failure, distinct from native output error and from the intentionally sharp guide corner.

The required condition at each intended smooth side join is

$$\det(q'_{arc},q'_{join})=0,\qquad \alpha=\cos^{-1}\left(\frac{|q'_{arc}\cdot q'_{join}|}{\|q'_{arc}\|\|q'_{join}\|}\right)\approx0.$$

The original sections satisfy tangent matching, but blending their different derivative magnitudes does not retain parallel derivatives at intermediate heights. Therefore the current section law cannot be promoted even if a CAD solid happens to look smooth. [All analytic smoothness samples](../../intermediate_section_study/20261109c/analytic_section_smoothness.json).

This identifies the next mathematical requirement: construct intermediate sections with an explicit G1 constraint (or a common smooth radial representation), preserve the original profiles, then repeat native fidelity tests. Adding more unconstrained coefficient-blended sections is insufficient.

## 8. Rotor repetition and supports are downstream

For blade j, rotate P about Y through phase_j=360j/N. In XZ coordinates, X_j=X cos(phase_j)-Z sin(phase_j), Z_j=X sin(phase_j)+Z cos(phase_j), with Y_j=Y. N changes repetition rather than the single-blade section or twist.

Shaft, hub, arms and supports follow the existing support definitions and contact construction in the [full mathematical model](../../../MATHEMATICAL_MODEL.md). They must be regenerated and rechecked for each newly accepted blade. This study does not send rejected experimental blades into rotor/support acceptance. Historical supported deliverables remain available in the original study.

## Conclusion and next implementation decision

Consistent correspondence plus dependent sections solves native creation for these eleven tested input sets. It does **not yet solve finished-surface fidelity**. The dense-section trial and analytic tangent check show that the section interpolation law needs explicit tangency preservation before further native refinement. Changing thickness, twist or approved bounds merely to obtain a solid would not address that requirement. The original default remains the verified reproduction baseline; the new default-input blade is an experimental surface with a different interpolation intention.

No CFD, structural, manufacturing or physical performance validation is claimed. Original references, rejected attempts, frozen input hashes, native parts and sampled evidence are preserved.

## Reproduction and evidence

- [Frozen study input definitions](../../../designs/helical_sweep_20261105)
- [Native construction outcomes](../../intermediate_section_study/20261109c/results.json)
- [Finished-body evaluation](../../intermediate_section_study/20261109c/evaluation.json)
- [Section equations and compatibility implementation](../../../helical_sections.py)
- [Native study runner](../../../tools/run_intermediate_section_study.py)
- [Finished-body equations and gate](../../../tools/finished_body_gate.py)
- [Read-only native evaluator](../../../tools/evaluate_intermediate_sections.py)
- [Original failure audit](../../helical_failure_audit/20261105/FAILURE_ANALYSIS.md)

Use new run and batch identifiers; archived output directories are never overwritten. Native operations run serially. API units are metres, with millimetre conversion at the boundary.
