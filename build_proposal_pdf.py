from pathlib import Path
import textwrap, json, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
from PIL import Image

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output/pdf'; TMP=ROOT/'tmp/pdfs'
OUT.mkdir(parents=True,exist_ok=True); TMP.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42})
NAVY='#16324a'; TEAL='#087f8c'; GOLD='#d69b2d'; GREY='#526475'; LIGHT='#edf3f7'
pdf=PdfPages(OUT/'VAWT_optimization_proposal.pdf')
manifest=[]

class Page:
    def __init__(self,n,title,subtitle='PROPOSED PROCEDURE | 31 OCTOBER 2026'):
        self.n=n; self.fig=plt.figure(figsize=(8.27,11.69),facecolor='white'); self.y=.845
        self.fig.text(.075,.953,'HELICAL VAWT  /  RESEARCH & OPTIMIZATION',fontsize=8,color=TEAL,weight='bold')
        self.fig.text(.075,.903,title,fontsize=21,color=NAVY,weight='bold')
        self.fig.text(.075,.868,subtitle,fontsize=8,color=GREY)
        self.fig.add_artist(plt.Line2D([.075,.925],[.85,.85],transform=self.fig.transFigure,color=TEAL,lw=1.4))
        self.fig.text(.075,.035,'Technical proposal v1.0  |  No aerodynamic results yet',fontsize=7,color=GREY)
        self.fig.text(.925,.035,f'{n:02d} / 20',ha='right',fontsize=8,color=NAVY)
    def heading(self,t):
        self.y-=.025; self.fig.text(.075,self.y,t,fontsize=12,color=TEAL,weight='bold',va='top'); self.y-=.029
    def para(self,t,width=99,size=10):
        lines=textwrap.wrap(t,width=width,break_long_words=False,break_on_hyphens=False)
        self.fig.text(.075,self.y,'\n'.join(lines),fontsize=size,color=NAVY,va='top',linespacing=1.45)
        self.y-=len(lines)*.016+.011
    def bullet(self,t): self.para('- '+t,width=97)
    def eq(self,t):
        self.y-=.006; self.fig.text(.10,self.y,t,fontsize=13,color=NAVY,va='top'); self.y-=.052
    def table(self,headers,rows,widths=None,fs=8.5):
        if widths is None: widths=[1/len(headers)]*len(headers)
        x=.075; total=.85; basey=self.y
        data=[headers]+rows
        for ri,row in enumerate(data):
            wrapped=[textwrap.wrap(str(v),max(10,int(w*105)),break_long_words=False,break_on_hyphens=False) or [''] for v,w in zip(row,widths)]
            h=max(len(a) for a in wrapped)*.014+.018
            if self.y-h<.075: raise ValueError(f'Table overflow page {self.n}: {self.y-h}')
            self.fig.add_artist(plt.Rectangle((.075,self.y-h),.85,h,transform=self.fig.transFigure,facecolor=NAVY if ri==0 else (LIGHT if ri%2 else 'white'),edgecolor='white',lw=.7))
            x=.075
            for a,w in zip(wrapped,widths):
                self.fig.text(x+.009,self.y-.010,'\n'.join(a),fontsize=fs,color='white' if ri==0 else NAVY,weight='bold' if ri==0 else 'normal',va='top',linespacing=1.25)
                x+=total*w
            self.y-=h
        self.y-=.016
    def note(self,t):
        self.para(t,width=109,size=8.8)
    def save(self):
        if self.y<.065: raise ValueError(f'Overflow page {self.n}: {self.y}')
        pdf.savefig(self.fig); self.fig.savefig(TMP/f'layout_{self.n:02d}.png',dpi=95)
        manifest.append({'page':self.n,'lowest_text_y':self.y}); plt.close(self.fig)

def box(ax,x,y,w,h,t,color=TEAL):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.012',facecolor=LIGHT,edgecolor=color,lw=1.3))
    ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=9,color=NAVY,linespacing=1.5)
def arrow(ax,a,b): ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':TEAL,'lw':1.5})

p=Page(1,'A defensible route to a better rotor','MULTI-FIDELITY PARAMETRIC OPTIMIZATION PROPOSAL')
p.para('An equation-based representation of the existing helical vertical-axis wind turbine, evaluated with several aerodynamic models and refined through sensitivity analysis, uncertainty-aware optimization and selected ANSYS CFD checks.')
ax=p.fig.add_axes([.075,.37,.85,.34]); ax.imshow(Image.open(ROOT/'reports/stl_inspection/assembly_comparison.png')); ax.axis('off')
p.fig.text(.075,.345,'Figure 1. Earlier STL inspection render: assembly with stand (left) and rotor (right).',fontsize=8,color=GREY)
p.fig.text(.075,.325,'Historical geometry illustration; not the cleaned native CAD or a simulation result.',fontsize=8,color=GREY)
p.y=.29
p.heading('The agreed design philosophy')
p.para('Use a fixed working envelope and consistent material/construction definitions. Maximize useful aerodynamic performance while controlling torque fluctuation and satisfying feasibility constraints. Track mass and inertia; impose no arbitrary mass cap.')
p.heading('Status and scope')
p.para('The native assembly is prepared. Geometry fitting, aerodynamic evaluation and optimization remain to be implemented. Physical fabrication and printing are outside scope.')
p.save()

p=Page(2,'Proposal at a glance')
p.heading('Research questions')
p.bullet('Which blade count and blade geometry offer the best energy-capture / torque-fluctuation compromise within the available space?')
p.bullet('Which parameters materially affect the objectives and constraints, including interactions and changes across operating conditions?')
p.bullet('When do inexpensive models agree with higher-fidelity evidence, and where must their predictions be discounted or rejected?')
p.heading('Reading map')
p.table(['Pages','Topic'],[['3-4','Verified baseline, scope, objectives and constraints'],['5-7','Geometry equations, parameter dependencies and feasibility'],['8-10','Operating conditions, polar data, evaluator hierarchy and verification'],['11-12','Ensemble calibration, uncertainty and targeted sampling'],['13-14','Sensitivity screening, dimension reduction and optimization'],['15-17','Data schemas, time histories, plots and reproducibility'],['18-19','Implementation gates, decision register and acceptance criteria'],['20','Sources and reference notes']],[.14,.86])
p.heading('What counts as success')
p.para('A feasible candidate must improve the declared performance metric against the reconstructed baseline under the same evaluation protocol. The improvement must survive numerical checks and higher-fidelity comparison, with remaining uncertainty disclosed. No global-optimum or experimental-validation claim will be made without supporting evidence.')
p.heading('Evidence labels used throughout')
p.para('VERIFIED: recorded CAD observations. PROPOSED: methods and decisions to implement. ILLUSTRATIVE: synthetic examples showing future data products. OPEN: inputs or limits not yet selected.')
p.save()

p=Page(3,'Baseline: what is established','VERIFIED CAD OBSERVATIONS | NOT AERODYNAMIC VALIDATION')
p.table(['Item','Recorded finding'],[['Mechanism','Shaft, hubs, arms and blades rotate together; stand remains stationary.'],['Native rotor','10 solid bodies in one part; native features include a loft, helix and patterns.'],['Assembly constraints','Base fixed, rotor floating; Concentric1 rotation unlocked; Distance2 = 150.00 mm preserves axial placement.'],['Shaft / base bore','Both measured 30.00 mm diameter: nominal radial clearance is zero.'],['Internal interferences','Three overlaps approximately 3.3 mm^3 each, all within the rotor part. Exact body pairs remain to be confirmed.'],['Motion check','Interactive rotation succeeded; no recorded angle-resolved 360-degree sweep was completed.'],['File verification','Working assembly rebuilt, saved, closed and reopened. Original Downloads files were left unchanged.']],[.25,.75])
p.heading('Interpretation for the proposed work')
p.para('The internal overlaps appear near lower arm-to-blade connections. They may represent intended joints. Confirm the body pairs, then unite intended connected regions in a separate analysis copy. Do not remove material simply because an interference is reported.')
p.para('Coincident shaft/bore faces need deliberate treatment when forming fluid regions. Mechanical mates do not prescribe CFD motion. The intended bearing/support region may need a simplified, explicitly documented fluid-geometry representation.')
p.heading('Baseline files and remaining measurements')
p.note('Working folder: output/verified_assembly/; open Assem vawt_verified.SLDASM with both referenced parts kept beside it. Evidence record: VERIFICATION.md in the same folder.')
p.para('Measure active blade height, reference radius, outside envelope, true section chord, local pitch, wrap and section shape from native CAD. The earlier 410-unit STL rotor extent is not automatically the active blade height. Material and construction details remain open.')
p.save()

p=Page(4,'Objectives, limits and fair comparisons')
p.heading('Optimization statement')
p.para('Within maximum outside diameter and total height, seek high useful aerodynamic energy capture and low torque fluctuation. Enforce geometry, clearance, structural and operating constraints once their limits are defined. Report mass and inertia without a hard mass cap.')
p.eq(r'$P=\overline{Q}\,\omega,\qquad C_P=P/(\frac{1}{2}\rho A_{ref}U^3)$')
p.eq(r'$Q_{rms,fluct}=\sqrt{\overline{(Q-\overline{Q})^2}}$')
p.para('Use a common dimensional torque reference for ripple comparisons, or report dimensional RMS torque directly. Avoid dividing by near-zero mean torque. All cycle averages must use the same converged-window rule.')
p.table(['Role','Definition'],[['Primary objective','Energy over a declared wind scenario: E = sum_j P(U_j, omega_j) h_j. If hours/probabilities are unavailable, use a labelled test-condition score.'],['Second objective','Torque fluctuation over specified operating points, with any aggregation weights declared.'],['Space constraints','D_out <= D_max; H_total <= H_max. Limits include blade edges and supports, not just the blade reference curve.'],['Physical feasibility','Stress, deflection, speed and clearance limits. Do not claim these pass until a relevant check is implemented.'],['Reported outcomes','Mass, inertia, peak loads, mean torque, Cp curves, runtime and uncertainty.']],[.25,.75])
p.heading('Important comparison rule')
p.para('If diameter or active height varies inside the envelope, maximizing Cp alone can favor a smaller turbine with lower total power. Use power/energy for the main spatial-resource comparison; retain Cp as a diagnostic. Separate aerodynamic shaft output from electrical output until a generator model is available.')
p.save()

p=Page(5,'From CAD to compact equations')
p.heading('Reference curve and local sections')
p.para('Use z as the analysis vertical coordinate and s = z/H. Native CAD uses a different axis convention; preserve a documented coordinate transform at import. Blade k is shifted by 2*pi*k/N about the shaft.')
p.eq(r'$\mathbf{x}_k(s)=[r(s)\cos\theta_k(s),\ r(s)\sin\theta_k(s),\ Hs]$')
p.eq(r'$\theta_k(s)=\theta_0+2\pi k/N+\Phi f(s)$')
p.para('Start with f(s)=s only if it reproduces the actual wrap. Fit r(s), c(s), beta(s) and section shape using a small spline basis where needed. Enforce f(0)=0 and f(1)=1. Use radians internally and explicit degree conversion at interfaces.')
p.eq(r'$\mathbf{X}(s,\xi)=\mathbf{x}_k(s)+c(s)[a(\xi,s)\mathbf{e}_1(s)+b(\xi,s)\mathbf{e}_2(s)]$')
p.para('The section basis vectors e1 and e2 specify the airfoil plane and orientation. Reconstruct them from CAD rather than assuming horizontal sections or sections normal to the centerline. Keep local airfoil pitch separate from reference-curve wrap.')
ax=p.fig.add_axes([.09,.21,.81,.22]); s=np.linspace(0,1,120)
ax.plot(.18*np.cos(1.8*s),s,color=TEAL,lw=3,label='Reference curve (schematic)')
for q in [.12,.48,.86]:
    x=.18*np.cos(1.8*q); ax.plot([x-.13,x+.13],[q,q],color=GOLD,lw=2)
    ax.text(x+.15,q,'local section',fontsize=8,va='center',color=GREY)
ax.set(xlabel='Horizontal projection (schematic)',ylabel='Normalized height s'); ax.set_xlim(-.3,.6); ax.grid(alpha=.15)
p.fig.text(.075,.15,'Figure 2. Geometry definitions only; not a fitted representation of the supplied blade.',fontsize=8,color=GREY)
p.y=.12; p.note('RK4 is a time integrator, not a curve-fitting method. Use least-squares/spline fitting for geometry and numerical integration only for governing evolution equations.')
p.save()

p=Page(6,'Parameters and their relationships')
p.table(['Input / group','Treatment and dependence'],[['Blade count N','Discrete search families. N = 2, 3, 4 is a provisional pilot set, not an approved physical limit. Expand if useful and feasible.'],['Reference diameter D, height H','May vary within the outside envelope. Baseline-sized studies provide an additional controlled comparison.'],['Chord or nominal solidity','Choose one independent coordinate: sigma = N*c_mean/D; derive the other. Define c_mean = integral_0^1 c(s) ds.'],['Wrap Phi; shape f(s)','Total wrap and one or a few smooth distribution coefficients; local airfoil pitch stays independent.'],['Pitch beta(s); taper c(s)','Begin with compact bases; add coefficients only when fitting accuracy or design evidence requires them.'],['Airfoil family / thickness','Categorical profiles or bounded shape coefficients; require appropriate polar data. Do not silently substitute a NACA profile for the baseline.'],['Supports and shaft','Include dimensions with a credible aerodynamic/structural evaluator; otherwise record as deferred, not insensitive.'],['Construction variables','Shell thickness, spar/shaft wall dimensions and component materials determine mass and inertia.']],[.27,.73],fs=8.1)
p.heading('Derived quantities are never separate optimizer knobs')
p.eq(r'$R=D/2,\quad \Delta\theta=2\pi/N,\quad \lambda=\omega R/U$')
p.para('For a constant-radius rotor use A_ref = D*H with an explicit diameter convention. For a variable-radius rotor define the projected swept area consistently, e.g. integral 2*r(z) dz, and report the actual outside envelope separately.')
p.para('Arm endpoints follow the blade attachment fraction and height. Preserve connected joints when chord, pitch, wrap or radius changes. Blade-count comparisons at fixed chord and at fixed solidity are different experiments and must be labelled.')
p.save()

p=Page(7,'Feasibility before aerodynamic ranking')
p.table(['Check','Implementation rule'],[['Geometry','Positive chord/thickness; closed sections; no inverted or self-intersecting surfaces; bounded curvature; valid CAD export.'],['Envelope / clearance','Measure complete outside bounds. Check blade-to-blade and rotor-to-stand clearances at relevant azimuths, including deflection allowance when available.'],['Connections','Confirm arm/blade and shaft/hub contact intent. Unite analysis geometry where appropriate; retain component identity for mass and structural checks.'],['Material / construction','Select a material per component group and a construction model. Composite blades need laminate data for structural analysis, not only density.'],['Loads / strength','Use evaluator loads with conservative screening, followed by structural checks. Limits and safety factors remain OPEN.'],['Solver validity','Detect non-convergence, unsupported geometry, out-of-range Reynolds numbers and polar extrapolation. Invalid is not equivalent to zero power.']],[.24,.76])
p.heading('Material policy')
p.para('Choose commercially relevant materials once for comparable candidates, with documented properties and provenance. Reinforced-fibreglass blades and metallic supporting components are possible candidates, not yet selected specifications. Commercial use establishes precedent, not suitability for this exact rotor [7].')
p.heading('Mass is a consequence, not an arbitrary restriction')
p.eq(r'$m=\int_V\rho_m\,dV,\qquad I=\int_V r_\perp^2\rho_m\,dV$')
p.para('Track mass and shaft-axis inertia. A solid CAD blade and a hollow composite shell of the same outside shape have different properties. Additional mass does not itself increase prescribed-speed aerodynamic power; it changes acceleration and structural loading.')
p.save()

p=Page(8,'Operating cases and airfoil evidence')
p.heading('Common inputs for every evaluator')
p.para('Define wind speed, density, viscosity, turbulence assumptions, shear assumptions, reference axis, rotational direction and azimuth convention. Sweep tip-speed ratio for each candidate, converting to RPM using its own reference radius.')
p.eq(r'$\omega=\lambda U/R,\qquad RPM=60\lambda U/(2\pi R)$')
p.para('A common TSR grid is useful for aerodynamic comparison. Actual energy capture also requires a declared speed-control policy. Do not optimize an independent, unconstrained RPM at every wind speed and call it realizable generator performance.')
p.heading('Airfoil polar database')
p.table(['Requirement','Record / check'],[['Coverage','Cl and Cd versus angle of attack and Reynolds number; include broad-angle treatment for VAWT operation.'],['Provenance','Profile coordinates, source, surface condition, transition assumptions, generation method and version.'],['Interpolation','Reynolds and angle interpolation rules; continuity; explicit extrapolation and unsupported-region flags.'],['Unsteady corrections','Dynamic-stall and flow-curvature assumptions; validate applicability at this rotor scale.'],['Uncertainty','Alternate credible polars or perturbations to test sensitivity to shared input errors.']],[.25,.75])
p.para('Local Re = rho*W*c/mu depends on the relative velocity W and chord, so changes in size, chord and speed change the required data coverage. Polar quality can dominate low-cost predictions [4].')
p.heading('Startup remains a separate question')
p.para('Prescribed-speed power curves do not prove self-starting. A startup study needs inertia, resisting torque, initial azimuth and an aerodynamic method credible near rest, where TSR-based formulas may be singular.')
p.save()

p=Page(9,'Evaluator hierarchy and limits')
p.table(['Evaluator','Use','Main limitation'],[['Corrected DMS','Broad screening of performance over many candidates.','Independent-slice assumptions and wake simplifications can bias rankings.'],['Actuator cylinder','A second low-cost estimate of induction and loading.','Steady implementations cannot supply resolved dynamic torque histories without an unsteady extension.'],['3D lifting-line / free vortex','Check helical geometry, finite-span effects and wake interactions.','Needs suitable sectional models; separated-flow/dynamic-stall accuracy remains limited.'],['Transient 3D CFD','Selected baseline, calibration cases and finalists.','High cost; results still depend on mesh, time step, turbulence treatment and convergence.']],[.24,.36,.40],fs=8.2)
p.heading('Why not ordinary horizontal-axis BEMT?')
p.para('VAWT blades encounter strongly changing inflow around a revolution. DMS combines blade-element and momentum ideas in a VAWT-specific formulation [1]. Comparative research demonstrates configuration-dependent errors, so DMS is a screening model rather than an unquestioned reference [2].')
p.heading('Helical wrap requires special care')
p.para('Stacked independent slices may capture phase cancellation of sectional torque, but not full spanwise/wake coupling. A low predicted wrap sensitivity can be a model limitation. Do not freeze wrap on that basis alone.')
p.heading('Capability gate')
p.para('For every requested output, record whether the evaluator actually supports it. A steady Cp solver cannot be assigned a torque-ripple weight. Tool selection and automation feasibility will be checked before custom solver development; QBlade documents DMS/AC workflows [3].')
p.save()

p=Page(10,'Verification before optimization')
p.heading('Separate numerical checks from physical validation')
p.table(['Layer','Required evidence'],[['Geometry reconstruction','Compare extracted CAD sections and surfaces with fitted geometry: maximum/RMS distance, chord, thickness, wrap, envelope and connection checks.'],['Implementation verification','Unit/sign tests, symmetry checks, force-to-torque transformations, power consistency and reproducible deterministic cases.'],['Numerical convergence','Refine azimuth and span resolution; tighten induction tolerances; test time step, wake discretization and averaging-window dependence where relevant.'],['Physical validation','Compare against suitable experimental cases across Reynolds number, solidity and TSR. Record mismatch in geometry and operating conditions.'],['Higher-fidelity comparison','Compare baseline and selected variants with converged CFD. CFD is a reference calculation, not experimental ground truth.']],[.27,.73])
p.heading('Dynamic equations and the role of RK4')
p.eq(r'$I\dot{\omega}=Q_{aero}-Q_{gen}-Q_{loss},\qquad \dot{\theta}=\omega$')
p.para('RK4 or an adaptive integrator can evolve these states and applicable dynamic-stall states. Select the integrator for stability and accuracy; demonstrate time-step convergence. An accurate integrator cannot repair a biased aerodynamic closure.')
p.heading('Acceptance tolerances')
p.para('Set numerical and fitting tolerances after a pilot study, relative to the smallest improvement we want to resolve. These are OPEN values. An improvement smaller than discretization error or model discrepancy is not a defensible gain.')
p.note('Dynamic-stall model behavior is supported by validation evidence, not merely by enabling a correction [5]. Startup and prescribed-RPM studies require distinct acceptance cases.')
p.save()

p=Page(11,'Calibrated ensemble, not a vote')
p.heading('Fusion protocol')
p.para('Standardize outputs first. Learn bias corrections and nonnegative weights from validation cases, separately for each output and only within supported operating regimes. Start with simple weights; introduce geometry-dependent weights only when data support them.')
p.eq(r'$\widehat{y}(\mathbf{x},\mathbf{u})=\sum_m w_m\,[y_m-b_m],\quad w_m\geq0,\quad\sum_m w_m=1$')
p.para('Here x is geometry, u is operating condition, and b_m is an estimated bias. Use held-out design families to assess generalization. Keep final verification cases outside weight fitting; otherwise apparent accuracy is optimistic.')
p.heading('Correlated errors and uncertainty')
p.para('Several solvers may share polars or stall models. Their errors are therefore correlated. For fixed linear weights, w^T Sigma w describes the residual covariance contribution, but total predictive uncertainty must also include calibration, inputs and model-form uncertainty.')
ax=p.fig.add_axes([.075,.25,.85,.23]); ax.set(xlim=(0,1),ylim=(0,1)); ax.axis('off')
box(ax,.02,.61,.25,.27,'DMS / AC / 3D wake\nCapability + validity checks')
box(ax,.37,.61,.25,.27,'Bias + weights\nHeld-out validation')
box(ax,.72,.61,.25,.27,'Prediction\n+ uncertainty')
arrow(ax,(.28,.75),(.36,.75)); arrow(ax,(.63,.75),(.71,.75))
box(ax,.37,.08,.60,.28,'Experimental benchmarks + selected CFD\nTrack reference uncertainty and shared errors',GOLD)
arrow(ax,(.57,.37),(.51,.60))
p.fig.text(.075,.22,'Figure 3. Proposed ensemble architecture. No weights have been fitted.',fontsize=8,color=GREY)
p.y=.18
p.para('Kalman filtering is better reserved for evolving-state estimation with observations, such as rotor speed and torque. This static design-ranking task is initially a calibrated ensemble or multi-fidelity surrogate problem.')
p.save()

p=Page(12,'Spend computation where it informs')
p.heading('Sampling and refinement loop')
p.para('Keep blade count and airfoil families as explicit categories. Within each family, sample independent continuous inputs with a space-filling design. Reject invalid geometry before expensive evaluation and record the rejection reason.')
p.table(['Pass','Selection strategy'],[['Pilot','Baseline plus representative feasible extremes and interior cases; measure runtime and numerical behavior.'],['Broad screening','Low-cost evaluations across the declared parameter space and operating grid.'],['Intermediate checks','Evaluate a diverse subset with the 3D wake model, including wrap changes and suspected low-model-validity regions.'],['Targeted CFD','Choose a mix of promising, uncertain, strongly disagreeing and representative cases. Include the baseline.'],['Update','Refit discrepancies/weights and surrogate; repeat until improvement and uncertainty justify stopping.']],[.25,.75])
p.heading('Avoid selection bias')
p.para('Checking only the apparent best design can miss systematic failures elsewhere. Reserve independent verification cases and include diverse geometry. Track where the training data are sparse and avoid treating extrapolation as confident interpolation.')
p.heading('Budget planning')
p.para('Begin with measured pilot runtimes rather than promised case counts. Total work scales with number of designs, operating cases, evaluators and resolution checks. Set a budget and allocate batches only after feasibility and runtime are known.')
p.para('A statistical surrogate can predict outputs cheaply after training. Its uncertainty and ranking accuracy must be validated separately from the underlying physics models. A surrogate of a biased solver inherits that bias.')
p.save()

p=Page(13,'Reduce dimensions using evidence')
p.heading('Step 1: remove redundancy, not physics')
p.para('Do not sample radius and diameter independently, or blade count, chord and solidity as three independent quantities. Parameterize smooth distributions with a compact basis; retain enough freedom to reproduce the baseline.')
p.heading('Step 2: screen across the supported domain')
p.para('Use Morris elementary-effects screening for inexpensive global exploration. Follow with total-effect and interaction analysis using Sobol-compatible designs or a validated surrogate where appropriate [6]. Ordinary independent-input Sobol analysis requires care with dependent inputs and feasibility filtering.')
p.heading('Step 3: freeze only when all gates pass')
p.bullet('Effects are small for energy/performance, torque fluctuation and every active constraint, rather than only mean Cp.')
p.bullet('Interactions are weak and uncertainty intervals support the conclusion across operating conditions and blade-count families.')
p.bullet('Credible evaluators agree; the small effect is not caused by missing physics or insufficient model resolution.')
p.bullet('Fixing the parameter changes predictions by less than a declared practical tolerance, verified on new cases.')
p.heading('Step 4: reassess near the candidate optimum')
p.para('Repeat screening in the narrowed region and perturb frozen variables around finalists. Store a reversible freeze log with range, chosen value, evidence, model version and reopening condition.')
p.heading('What we will not infer')
p.para('A model that omits arm drag cannot prove arms are unimportant. A steady model cannot prove low torque ripple. PCA of inputs measures variation in the sampled inputs, not influence on aerodynamic performance.')
p.save()

p=Page(14,'Optimization and candidate ranking')
p.heading('Maintain a feasible Pareto set')
p.para('Maximize scenario energy (or a declared interim score) and minimize torque fluctuation. A candidate is dominated if another feasible candidate is no worse on both and better on at least one. Report the resulting trade-off rather than inventing a universal combined score.')
p.heading('Optimization sequence')
p.bullet('Optimize each discrete family with the validated surrogate or affordable evaluator. Use bounded derivative-free / mixed-variable methods suited to the final schema.')
p.bullet('Re-evaluate proposed candidates using the actual evaluators. Surrogate predictions alone do not qualify a finalist.')
p.bullet('Select higher-fidelity cases using improvement potential, uncertainty and diversity. Update the model and Pareto set.')
p.bullet('Check robustness to polars, wind assumptions, geometry tolerances and the declared control policy.')
p.heading('Rank confidence as well as predicted performance')
p.para('When calibrated uncertainty supports it, compare conservative performance estimates or probability of improvement. Do not interpret an arbitrary disagreement band as a statistical confidence interval. Large disagreement makes a candidate unresolved, not automatically good or bad.')
p.heading('Stopping and claim rules')
p.para('Stop when the budget is reached, reliable improvement stalls, or remaining uncertainty prevents meaningful ranking. State the searched domain and untested regions. A defensible conclusion is a predicted improvement within the tested space, supported by selected higher-fidelity checks.')
p.para('Report baseline-relative gain with its reference value, units, operating conditions and uncertainty. If baseline power is near zero, use absolute improvement rather than an unstable percentage.')
p.save()

p=Page(15,'Data design: linked, auditable records')
p.table(['Dataset / key','Required content'],[['designs / design_id','Independent geometry inputs; derived dimensions; discrete categories; material and construction IDs; geometry hash and parent ID.'],['geometry_checks / check_id','Design ID; reconstruction and envelope errors; clearance/connection findings; pass/fail; reason and check version.'],['cases / case_id','Design ID; U, rho, mu, TSR, omega, control policy; inflow assumptions and coordinate convention.'],['runs / run_id','Case ID; evaluator/version; settings hash; polar ID; runtime; convergence; warnings; output path.'],['metrics / run_id','Mean Cp/power/torque, torque RMS fluctuation, peak loads and averaging interval; null where unsupported.'],['validation / validation_id','Prediction and reference IDs; reference type; discrepancy; reference uncertainty; train/holdout role.'],['ensemble / prediction_id','Case ID; contributing run IDs; bias/weight versions; prediction; uncertainty method; applicability flag.'],['decisions / decision_id','Sensitivity freeze decisions, candidate selection reason, feasibility and Pareto status.']],[.29,.71],fs=8.2)
p.heading('Units, nulls and provenance')
p.para('Store SI units internally, with units in field names or a versioned schema. Use JSON for input/settings records, CSV or Parquet for tabular outputs and arrays for time histories. Missing, unsupported, failed and zero are distinct states.')
p.para('IDs link records without duplicating inputs. Hash the canonical input, polar data and solver settings for caching. A changed input or solver version produces a new run; never silently overwrite evidence.')
p.save()

p=Page(16,'Example records and time histories','ILLUSTRATIVE DATA STRUCTURE | NOT SIMULATION RESULTS')
p.para('The following records demonstrate the layout only. Blank numerical outputs are intentional: no aerodynamic evaluation has been performed.')
p.table(['Run','Design / case','Evaluator','Cp','Status'],[['R0001','D0001 / C0001','DMS','null','planned'],['R0002','D0001 / C0001','AC','null','planned'],['R0003','D0001 / C0001','3D wake','null','planned'],['R0004','D0002 / C0002','DMS','null','planned']],[.14,.25,.22,.12,.27],fs=8.3)
p.heading('Example design object')
code='''{
  "design_id": "D0001",
  "status": "baseline_pending_measurement",
  "blade_count": 3,
  "diameter_ref_m": null,
  "active_height_m": null,
  "wrap_total_rad": null,
  "geometry_basis_version": "proposed_v1",
  "material_spec_id": null,
  "construction_spec_id": null
}'''
p.fig.text(.09,p.y,code,fontfamily='DejaVu Sans Mono',fontsize=9,color=NAVY,va='top',linespacing=1.4); p.y-=.235
p.heading('Time-history fields')
p.para('run_id, revolution_index, time_s, azimuth_rad, omega_rad_s, Q_aero_Nm, blade_id, force components and section_id where available. Store rotor-total and per-blade outputs distinctly. A prescribed-speed run records constant omega; a startup run records its evolution.')
p.para('Derive cycle statistics from the stored converged interval. Retain transient cycles for diagnosis and record why they were excluded. Resample onto common azimuth bins before comparing periodic loads across evaluators.')
p.save()

p=Page(17,'What the analysis outputs will show','SYNTHETIC PLOTS | FORMAT DEMONSTRATION ONLY')
axes=[p.fig.add_axes([.10,.55,.35,.23]),p.fig.add_axes([.57,.55,.35,.23]),p.fig.add_axes([.10,.20,.35,.23]),p.fig.add_axes([.57,.20,.35,.23])]
x=np.linspace(.3,4,70)
for shift,col,label in [(0,TEAL,'Model A'),(.25,GOLD,'Model B'),(-.15,NAVY,'Model C')]:
    y=.30*np.exp(-((x-2-shift)/1.15)**2)-.025
    axes[0].plot(x,y,color=col,label=label)
axes[0].set(xlabel='Tip-speed ratio',ylabel='Illustrative Cp',title='A. Performance curves'); axes[0].legend(fontsize=6)
a=np.linspace(0,360,150); axes[1].plot(a,1+.3*np.sin(np.deg2rad(3*a)),color=TEAL)
axes[1].plot(a,1.03+.12*np.sin(np.deg2rad(3*a)),color=GOLD)
axes[1].set(xlabel='Azimuth (deg)',ylabel='Illustrative torque (a.u.)',title='B. Torque fluctuation')
axes[2].barh(['Pitch','Chord','Wrap','Taper'],[.5,.7,.4,.12],color=[TEAL,NAVY,GOLD,GREY]); axes[2].set(xlabel='Illustrative total effect',title='C. Sensitivity + uncertainty'); axes[2].errorbar([.5,.7,.4,.12],range(4),xerr=[.06,.09,.12,.06],fmt='none',ecolor='black',capsize=3)
xx=np.array([.1,.16,.23,.32,.44]); yy=np.array([.7,.82,.9,.96,1.0]); axes[3].plot(xx,yy,'o-',color=TEAL)
axes[3].set(xlabel='Torque ripple (a.u.; lower is better)',ylabel='Energy score (a.u.)',title='D. Pareto trade-off')
for ax in axes:
    ax.tick_params(labelsize=7); ax.xaxis.label.set_size(8); ax.yaxis.label.set_size(8); ax.title.set_size(10); ax.grid(alpha=.15)
p.fig.text(.075,.48,'Read A/B across the same geometry and operating definition. Read C across models,',fontsize=8,color=GREY)
p.fig.text(.075,.463,'objectives and domains; the synthetic ranking is not a parameter-freezing decision.',fontsize=8,color=GREY)
p.y=.13; p.note('Figure 4. Synthetic examples only. None of these curves, rankings or gains were obtained from the supplied rotor. Final plots will include case IDs, model versions, uncertainty definitions and units.')
p.save()

p=Page(18,'Implementation gates and deliverables')
p.table(['Gate','Work product','Proceed when'],[['G0: specification','Envelope, wind scenario, material/construction policy and output definitions.','Open values are resolved or explicitly scoped as scenarios.'],['G1: geometry','CAD extraction; compact equations; reconstruction report; feasibility checker.','Baseline fidelity and connection/envelope checks meet declared tolerances.'],['G2: evaluators','Polar database; common adapters; numerical checks; benchmark report.','Each model has a documented valid domain and supported outputs.'],['G3: screening','Feasible sample set; sensitivity results; interaction analysis; freeze log.','Conclusions survive uncertainty and cross-model checks.'],['G4: optimization','Calibrated ensemble/surrogate; candidate Pareto set; active-learning history.','Held-out accuracy is adequate for meaningful selection.'],['G5: verification','Baseline/finalist CFD and structural feasibility checks as applicable.','Gains exceed relevant uncertainty; unresolved limitations are disclosed.']],[.20,.42,.38],fs=8.1)
p.heading('ANSYS verification protocol')
p.para('Import a separate analysis geometry copy, resolve intended joints, and construct rotating and stationary fluid regions. Use transient rotation for final helical-rotor assessment. Establish domain, mesh, time-step, averaging and revolution convergence before ranking finalists.')
p.para('Retain compatible boundary conditions and output definitions across baseline and variants. Record cell count, near-wall treatment, turbulence model, interface treatment and residual/load convergence. Check available Student-license limits before choosing case size; do not assume installation alone resolves licensing.')
p.heading('No premature promises')
p.para('Schedule and case counts will follow pilot runtimes. Geometry-only, aerodynamic-only and structurally feasible milestones are distinct; incomplete gates remain visible in the report.')
p.save()

p=Page(19,'Decisions, risks and next actions')
p.table(['Open decision','How it will be resolved'],[['Working envelope','Select D_out,max and H_total,max; distinguish active blade height from overall shaft/stand height.'],['Wind scenario / control','Choose operating wind speeds and weights; define TSR/RPM limits and speed-control policy.'],['Baseline geometry','Extract CAD sections and orientations; identify airfoil shape; measure radius, chord, pitch and wrap.'],['Materials / construction','Choose component specifications and credible shell/shaft definitions; acquire properties and sources.'],['Search bounds','Set feasible ranges after reconstruction; pilot N=2,3,4 only as an explicitly provisional computational choice.'],['Physical limits','Choose load, stress, deflection and clearance limits before declaring full feasibility.'],['Software / runtime','Confirm tool availability, licensing, model capability and automation; measure pilot evaluation costs.']],[.29,.71],fs=8.3)
p.heading('Principal risks and responses')
p.para('Shared polar errors: test alternative credible data. Low-Re or stall mismatch: validate locally and flag extrapolation. Hidden 3D effects: retain 3D wake/CFD checks. False sensitivity conclusions: compare outputs, models and domains. Optimizer exploitation of model error: validate diverse and adversarial candidates, not only the predicted winner.')
p.heading('Immediate authorized implementation sequence')
p.para('First build the parameter/data specification and extract the native baseline geometry. Next establish one verified inexpensive evaluator plus common interfaces, then add complementary models. Do not train ensemble weights before obtaining reference cases. Reuse the existing straight-blade generator only where its geometry conventions and functions apply; it is not the current helical rotor model.')
p.save()

p=Page(20,'Sources and evidence register','PRIMARY DOCUMENTATION, RESEARCH AND LOCAL CAD OBSERVATIONS')
refs=[
('1. QBlade - Double Multiple Streamtube Method','VAWT-specific DMS formulation and underlying assumptions.','https://docs.qblade.org/src/theory/aerodynamics/dms/dmst.html'),
('2. Ferreira et al. (2014) - Comparison of aerodynamic models for VAWTs','Model comparisons and configuration-dependent streamtube errors. DOI: 10.1088/1742-6596/524/1/012125.','https://www.sandia.gov/research/publications/details/comparison-of-aerodynamic-models-for-vertical-axis-wind-turbines-2014-01-01/'),
('3. QBlade - DMS/AC Analysis Overview','Documented low-cost VAWT analysis workflow.','https://docs.qblade.org/src/user/bem/dms.html'),
('4. Bedon et al. (2014) - Evaluation of aerodynamic databases','Dependence of VAWT predictions on aerodynamic database quality and coverage.','https://www.sciencedirect.com/science/article/abs/pii/S1364032114005784'),
('5. Dyachuk and Goude (2015) - Dynamic stall in DMS','Validation comparison of dynamic-stall treatments. DOI: 10.3390/en8021353.','https://www.mdpi.com/1996-1073/8/2/1353'),
('6. SALib documentation','Morris and Sobol analysis methods; sampling and estimator requirements.','https://salib.readthedocs.io/en/main/api/SALib.analyze.html'),
('7. Windside - manufacturer product materials','Commercial materials precedent only; not qualification for this rotor.','https://windside.com/products/')]
for title,desc,url in refs:
    p.fig.text(.075,p.y,title,fontsize=9,color=TEAL,weight='bold',va='top',url=url); p.y-=.024
    p.para(desc,width=112,size=8.6)
    p.fig.text(.075,p.y,'Open source document',fontsize=8,color=TEAL,url=url,va='top'); p.y-=.031
p.heading('Local evidence and document status')
p.note('CAD observations: output/verified_assembly/VERIFICATION.md and reports/native_assembly_inspection.md. Figure 1: reports/stl_inspection/assembly_comparison.png, an earlier STL render. Figures 2-4 are newly drawn schematics or synthetic illustrations. Online sources checked 31 October 2026.')
p.note('This proposal records the agreed research direction. Numerical bounds, material grades, tolerances, weights and predicted gains remain unassigned until evidence supports them. No physical testing, validated rotor performance or completed CFD results are claimed.')
p.save()
pdf.infodict().update(Title='Helical VAWT - Multi-fidelity Parametric Optimization Proposal',Author='Project technical proposal',Subject='Geometry, constraints, ensemble validation, sensitivity and optimization procedure',Keywords='VAWT, helical, DMS, actuator cylinder, optimization, uncertainty')
pdf.close()
(TMP/'layout_manifest.json').write_text(json.dumps(manifest,indent=2))
# A reproducible, deliberately empty results template accompanies the source.
with (TMP/'example_evaluator_results.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['run_id','design_id','case_id','evaluator','Cp_mean','validity','status'])
    for i,m in enumerate(['DMS','AC','3D_wake'],1): w.writerow([f'R{i:04}','D0001','C0001',m,'','not_evaluated','planned'])
print(OUT/'VAWT_optimization_proposal.pdf')
print('Pages:',len(manifest))
