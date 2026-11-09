"""Create standalone scientific figures and a reproducible parametric modeling report."""
import json
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tools'))
from profile_placement import extract_profiles,curve,place,twist_angle_deg
from helical_thickness import deform_profiles,chord_frame
from helical_sections import intermediate_profiles
from finished_body_gate import equation_samples

OUT=ROOT/'output/parametric_model_report/20261109'

def save(fig,name):
 fig.savefig(OUT/'figures'/name,dpi=190,bbox_inches='tight',facecolor='white');plt.close(fig)

def main():
 (OUT/'figures').mkdir(parents=True,exist_ok=True)
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
 inputs=json.loads((ROOT/'output/native_loft_reconstruction/sectionsc1109base/inputs.json').read_text())
 source,_=extract_profiles();settings=inputs['settings']
 fig,axes=plt.subplots(1,3,figsize=(14,5.7),layout='constrained')
 for ax,field,title,values in zip(axes,['chord_scale','thickness_ratio_multiplier','guide_radius_mm'],['Chord scale: entire outline','Thickness: normal to fixed chord','Guide radius: position around shaft'],[[.8,1.,1.2],[.8,1.,1.2],[110.,120.,130.]]):
  for value,color in zip(values,['#246da0','#35964d','#bb692a']):
   p=deform_profiles(source,value if field=='chord_scale' else 1.,value if field=='thickness_ratio_multiplier' else 1.,True)[0]
   pts=np.concatenate([curve(s,150) for s in p['segments']])
   if field=='guide_radius_mm':
    cfg=dict(settings);cfg[field]=value;world=place(pts,0.,cfg);x,y=world[:,0],world[:,2]
   else:x,y=pts[:,0],pts[:,1]
   # Draw separate segments to avoid spurious straight connections.
   for segment in p['segments']:
    q=curve(segment,150)
    if field=='guide_radius_mm':
     w=place(q,0.,cfg);ax.plot(w[:,0],w[:,2],color=color,label=str(value) if segment is p['segments'][0] else None)
    else:ax.plot(q[:,0],q[:,1],color=color,label=str(value) if segment is p['segments'][0] else None)
  ax.set_title(title);ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend(title={'chord_scale':'Chord scale','thickness_ratio_multiplier':'Thickness multiplier','guide_radius_mm':'Guide radius (mm)'}[field],fontsize=8,loc='upper center',bbox_to_anchor=(.5,-.18),ncol=3);ax.set_xlabel('X (mm)' if field=='guide_radius_mm' else 'Local radial coordinate (mm)');ax.set_ylabel('Z (mm)' if field=='guide_radius_mm' else 'Local tangential coordinate (mm)')
 fig.suptitle('Shape controls: one parameter changes at a time; recovered bottom profile')
 save(fig,'01_shape_controls.png')
 fig,axes=plt.subplots(1,3,figsize=(14,4),layout='constrained');s=np.linspace(0,1,301)
 for a in [-.4,0.,.4]:
  cfg=dict(settings);cfg['twist_distribution']=a
  axes[0].plot(twist_angle_deg(s,cfg),s*410,label=f'a={a:+.1f}')
 axes[0].set(xlabel='Guide angle (degrees)',ylabel='Height Y (mm)',title='a redistributes twist; endpoints stay fixed');axes[0].legend();axes[0].grid(alpha=.2)
 for phi in [90,123,150]:
  cfg=dict(settings);cfg['total_twist_deg']=phi
  axes[1].plot(twist_angle_deg(s,cfg),s*410,label=f'Phi={phi} deg')
 axes[1].set(xlabel='Guide angle (degrees)',ylabel='Height Y (mm)',title='Phi changes total top-to-bottom rotation');axes[1].legend();axes[1].grid(alpha=.2)
 axes[2].set_axis_off()
 axes[2].set_title('N repeats the blade around the shaft')
 for index,n in enumerate([2,3,4]):
  inset=axes[2].inset_axes([index/3,.25,.3,.5])
  angle=np.linspace(0,2*np.pi,201);inset.plot(np.cos(angle),np.sin(angle),color='#aaaaaa',lw=1)
  phases=np.arange(n)*2*np.pi/n
  for phase in phases:inset.plot([0,np.cos(phase)],[0,np.sin(phase)],color='#246da0')
  inset.scatter(np.cos(phases),np.sin(phases),s=35,color='#246da0');inset.scatter([0],[0],s=12,color='#222222')
  inset.set_title(f'N={n}\n{360/n:.0f} deg spacing',fontsize=10);inset.set_aspect('equal');inset.set_axis_off()
 save(fig,'02_twist_and_count.png')
 points,normals,groups=equation_samples(inputs)
 fig=plt.figure(figsize=(12,7),layout='constrained');ax=fig.add_subplot(121,projection='3d');bx=fig.add_subplot(122)
 q=points[:3267].reshape(33,3,33,3)
 for j in range(3):
  a=q[:,j];ax.plot_surface(a[:,:,0],a[:,:,2],a[:,:,1],alpha=.42,color=['#348abd','#62ad79','#cc9c4a'][j],linewidth=0)
 profiles=intermediate_profiles(deform_profiles(source,1.,1.,True),9)
 for p in profiles:
  for segment in p['segments']:
   w=place(curve(segment,100),p['height_fraction'],settings);original=p['height_fraction'] in (0.,.5,1.)
   ax.plot(w[:,0],w[:,2],w[:,1],color='#222222' if original else '#777777',linewidth=1.6 if original else .65)
 guide=points[groups=='guide'];ax.plot(guide[:,0],guide[:,2],guide[:,1],color='#bd2727',lw=2)
 ax.set(xlabel='X (mm)',ylabel='Z (mm)',zlabel='Y height (mm)',title='Explicit intended skin and nine section planes');ax.set_box_aspect((1,1,1.8));ax.view_init(22,-58)
 for j,p in enumerate(source):
  for segment in p['segments']:
   xy=curve(segment,150);bx.plot(xy[:,0],xy[:,1],color=['#246da0','#35964d','#bb692a'][j],label=f"s={p['height_fraction']}" if segment is p['segments'][0] else None)
 bx.set(xlabel='Local radial coordinate (mm)',ylabel='Local tangential coordinate (mm)',title='Three distinct recovered source outlines');bx.set_aspect('equal');bx.legend();bx.grid(alpha=.2)
 fig.suptitle('New interpolation intention at default inputs; this is not the historical native surface')
 save(fig,'03_intended_surface.png')
 evaluation=json.loads((ROOT/'output/intermediate_section_study/20261109c/evaluation.json').read_text())
 fig,axes=plt.subplots(1,2,figsize=(13,4.4),layout='constrained');labels=[r['case'].replace('doe1105','') for r in evaluation];x=np.arange(len(labels))
 for group in ['guide','original_profile','skin']:
  axes[0].plot(x,[r['finished_body']['max_errors_mm'][group] for r in evaluation],marker='o',label=group)
 axes[0].set_yscale('log');axes[0].set(ylabel='Maximum sampled distance (mm)',title='Creation succeeds; finished-shape errors remain',xticks=x,xticklabels=labels);axes[0].legend();axes[0].grid(alpha=.2)
 axes[1].bar(x,[r['finished_body']['conservative_radius_upper_mm'] for r in evaluation],color='#4388a8');axes[1].axhline(137.9674914715258,color='#b42d28',ls='--',label='Fixed R_max');axes[1].set(ylabel='Conservative native radius upper (mm)',title='Independent fixed-envelope check',xticks=x,xticklabels=labels);axes[1].legend();axes[1].grid(axis='y',alpha=.2)
 save(fig,'04_native_evaluation.png')
 rows=[]
 for r in evaluation:
  gate=r['finished_body'];case=r['case'].replace('doe1105','');run=r['run']
  rows.append(f"| {case} | Built, zero faults | {gate['max_errors_mm']['skin']:.6f} | {gate['max_normal_error_deg']:.3f} | {gate['conservative_radius_upper_mm']:.6f} | Rejected by fidelity gate | [Part](../../native_loft_reconstruction/{run}/reconstructed_blade.SLDPRT) |")
 table='\n'.join(rows)
 report=REPORT.replace('@TABLE@',table)
 (OUT/'REPORT.md').write_text(report,encoding='utf-8')
 print(OUT/'REPORT.md')

REPORT=r'''# How the parametric blade is defined, generated and checked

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
@TABLE@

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
'''

if __name__=='__main__':main()
