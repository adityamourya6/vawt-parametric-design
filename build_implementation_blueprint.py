"""Author the agreed research blueprint. Does not run aerodynamic optimization."""
from pathlib import Path
import json, textwrap
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Polygon

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output/pdf'; TMP=ROOT/'tmp/blueprint_pdf'
OUT.mkdir(parents=True,exist_ok=True); TMP.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42})
NAVY='#17334b'; TEAL='#087e8b'; GOLD='#ba8120'; GRAY='#536677'; LIGHT='#edf3f7'
TOTAL=30; manifest=[]
pdf=PdfPages(OUT/'VAWT_implementation_blueprint.pdf')

class Page:
    def __init__(self,n,title,sub='IMPLEMENTATION SPECIFICATION  /  01 NOVEMBER 2026'):
        self.n=n; self.y=.845; self.fig=plt.figure(figsize=(8.27,11.69),facecolor='white')
        self.fig.text(.075,.953,'HELICAL VAWT  /  DATA-DRIVEN DESIGN',fontsize=8,color=TEAL,weight='bold')
        self.fig.text(.075,.904,title,fontsize=20,color=NAVY,weight='bold')
        self.fig.text(.075,.868,sub,fontsize=8,color=GRAY)
        self.fig.add_artist(plt.Line2D([.075,.925],[.85,.85],transform=self.fig.transFigure,color=TEAL,lw=1.3))
        self.fig.text(.075,.035,'Blueprint v2.0  |  Specification, not completed simulation evidence',fontsize=7,color=GRAY)
        self.fig.text(.925,.035,f'{n:02d} / {TOTAL}',ha='right',fontsize=8,color=NAVY)
    def h(self,t):
        self.y-=.023; self.fig.text(.075,self.y,t,fontsize=12,color=TEAL,weight='bold',va='top');self.y-=.029
    def p(self,t,size=10,width=99):
        lines=textwrap.wrap(t,width=width,break_long_words=False,break_on_hyphens=False)
        self.fig.text(.075,self.y,'\n'.join(lines),fontsize=size,color=NAVY,va='top',linespacing=1.4)
        self.y-=len(lines)*.016+.012
    def b(self,t):self.p('- '+t,width=97)
    def eq(self,t,size=12):
        self.fig.text(.10,self.y-.004,t,fontsize=size,color=NAVY,va='top'); self.y-=.051
    def table(self,headers,rows,widths=None,size=8.4):
        widths=widths or [1/len(headers)]*len(headers)
        for ri,row in enumerate([headers]+rows):
            cells=[textwrap.wrap(str(v),max(10,int(w*106)),break_long_words=False,break_on_hyphens=False) or [''] for v,w in zip(row,widths)]
            height=max(map(len,cells))*.014+.017
            if self.y-height<.073:raise ValueError(f'Page {self.n} table overflow {self.y-height}')
            self.fig.add_artist(plt.Rectangle((.075,self.y-height),.85,height,transform=self.fig.transFigure,facecolor=NAVY if ri==0 else (LIGHT if ri%2 else 'white'),edgecolor='white',lw=.6))
            xx=.075
            for cell,w in zip(cells,widths):
                self.fig.text(xx+.008,self.y-.010,'\n'.join(cell),fontsize=size,color='white' if ri==0 else NAVY,weight='bold' if ri==0 else 'normal',va='top',linespacing=1.25);xx+=.85*w
            self.y-=height
        self.y-=.016
    def code(self,t):
        self.fig.text(.085,self.y,t,fontfamily='DejaVu Sans Mono',fontsize=8.2,color=NAVY,va='top',linespacing=1.35)
        self.y-=len(t.splitlines())*.014+.014
    def save(self):
        if self.y<.063:raise ValueError(f'Page {self.n} overflow: {self.y}')
        self.fig.canvas.draw()
        renderer=self.fig.canvas.get_renderer()
        bounds=[]
        for obj in self.fig.texts:
            box=obj.get_window_extent(renderer).transformed(self.fig.transFigure.inverted())
            if box.x0<.03 or box.x1>.975 or box.y0<.017:bounds.append(obj.get_text()[:80])
        if bounds:raise ValueError(f'Page {self.n} out-of-page text: {bounds}')
        pdf.savefig(self.fig);self.fig.savefig(TMP/f'layout_{self.n:02}.png',dpi=90)
        manifest.append({'page':self.n,'remaining_y':round(self.y,4),'bounds_findings':bounds});plt.close(self.fig)

def node(ax,x,y,w,h,t,decision=False,color=TEAL):
    if decision:
        ax.add_patch(Polygon([(x+w/2,y+h),(x+w,y+h/2),(x+w/2,y),(x,y+h/2)],closed=True,facecolor=LIGHT,edgecolor=color,lw=1.3))
    else:ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.008',facecolor=LIGHT,edgecolor=color,lw=1.3))
    ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=9,color=NAVY,linespacing=1.3)
def arrow(ax,a,b,label='',color=TEAL):
    ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':color,'lw':1.3})
    if label:ax.text((a[0]+b[0])/2+.012,(a[1]+b[1])/2,label,fontsize=8,color=color)
def flowaxes(p,bottom=.15,height=.64):
    a=p.fig.add_axes([.075,bottom,.85,height]);a.set(xlim=(0,1),ylim=(0,1));a.axis('off');return a

# 01
p=Page(1,'The implementation blueprint')
p.p('A complete procedure for taking the present native SolidWorks rotor through parameterization, geometry checks, aerodynamic evaluation, Bayesian optimization and final verification. The project studies a rotating shaft, hubs, arms and blades on a stationary stand.')
p.h('The decisions adopted in this specification')
p.table(['Decision','Adopted plan'],[['Design variables','Seven continuous inputs and one discrete blade-count input.'],['Objectives','Maximize a declared three-hour aerodynamic energy scenario; minimize aggregated torque RMS fluctuation.'],['Optimizer','Constrained multi-objective Bayesian optimization with Gaussian-process surrogates and qLogNEHVI.'],['Initial campaign','480 development designs, including screening and space-filling exploration; 180 Bayesian additions; 60 sealed validation designs.'],['Expansion','720 is a checkpoint. Release more batches only if needed, up to a 2,000-geometry planning ceiling.'],['Unsteady requirement','72 initial paired designs, every Bayesian proposal, and 60 sealed designs receive the six-case unsteady protocol.'],['Final verification','Four candidate finalists plus baseline, six operating conditions each: 30 CFD cases for full objective coverage.'],['Final selection','Choose three roles from the verified candidates: energy, acceptable-energy low ripple, and compromise.']],[.26,.74])
p.h('What this document does and does not establish')
p.p('This is a specific proposed architecture. The current helical generator, validation scripts and optimizer are not yet implemented. Nominal operating values and acceptance tolerances are study defaults, not measured properties. Missing physical inputs remain visible release gates, rather than invented facts.')
p.p('Coverage audit: 20/20 topics covered. Specification score: 92/100 under the rubric on pages 28-29. This score evaluates documentation completeness, not turbine performance or software readiness.',size=9.5)
p.save()

# 02
p=Page(2,'Starting point and terminology')
p.table(['Term / status','Meaning'],[['Baseline CAD - available','output/verified_assembly/Assem vawt_verified.SLDASM plus both referenced parts. The preparation record is VERIFICATION.md.'],['Verified assembly facts','Base fixed; rotor floating; unlocked concentric rotation; 150 mm axial mate. Ten rotor solids; one base solid.'],['Geometry still to resolve','Three approximately 3.3 mm^3 rotor-only overlaps; exact body pairs not confirmed. Shaft and base bore both 30 mm: zero nominal radial clearance.'],['Design / geometry','One unique parameter vector and its generated geometry, identified by a canonical hash.'],['Operating case','One design at specified wind, rotational speed and environmental settings.'],['Solver run','One evaluator solving one operating case at a declared resolution.'],['Bayesian iteration','One proposal batch, subsequent real model evaluations and a surrogate update.'],['Finalist','A preselected candidate for independent higher-fidelity checks; not automatically a winning or fully feasible design.']],[.29,.71])
p.h('Status boundary')
p.p('The existing generator.py reconstructs a different straight-blade reference rotor. It is not an implemented parametric generator for this helical model. Reuse only applicable functions after checking coordinate and section conventions. No aerodynamic optimization has run.')
p.h('Coordinate and evidence conventions')
p.p('Use metres, radians, seconds, newtons and watts internally; report energy in Wh for the declared scenario. The analysis vertical axis is z. Record the rigid transform from the native SolidWorks axes. Preserve originals; generated analysis copies receive design IDs and versions.')
p.save()

# 03
p=Page(3,'Flowchart A: the complete project')
ax=flowaxes(p,bottom=.13,height=.69)
steps=[('Current CAD + measured configuration',.91),('Fit baseline curves and section frames',.79),('Verify parametric generator against CAD',.67),('Pilot + evaluator verification + benchmarks',.55),('Initial sampling + sensitivity + paired data',.43),('Fit calibration + GP models; start Bayesian loop',.31),('Stop gate; freeze model and finalist shortlist',.19),('Sealed validation + CFD + structural checks',.07)]
for label,yy in steps:node(ax,.19,yy,.62,.075,label)
for (_,a),(_,b) in zip(steps,steps[1:]):arrow(ax,(.5,a),(.5,b+.075))
ax.text(.85,.69,'Fail:\nrepair and\nrepeat gate',fontsize=8,color=GOLD,va='center')
arrow(ax,(.82,.70),(.92,.70),color=GOLD)
p.y=.135;p.p('Final output: verified trade-offs, selected CAD and parameter files, baseline comparison, data provenance and declared remaining uncertainty. A failed verification reopens a versioned campaign; it does not become a silent exception.',size=9,width=111)
p.save()

# 04
p=Page(4,'Exactly eight independent parameters')
p.p('Let subscript 0 denote measured baseline values. These relative ranges are adopted pilot search bounds. They require a feasibility pilot before release. D is the blade reference diameter, not the complete outside envelope.')
p.table(['Input','Definition','Proposed pilot range'],[['D','Reference diameter, m','0.8 D0 to D0'],['H','Active blade height, m','0.8 H0 to H0'],['sigma','Nominal solidity N*c_mean/D','0.8 sigma0 to 1.2 sigma0'],['Phi','Magnitude of total helical wrap','0.75 Phi0 to 1.25 Phi0; preserve handedness'],['beta','Pitch at the baseline reference station','beta0 minus 5 deg to beta0 plus 5 deg'],['tau','Chord-taper perturbation','-0.20 to +0.20; baseline = 0'],['a','Wrap-distribution perturbation','-0.30 to +0.30; baseline = 0'],['N','Equally spaced blade count','2, 3 or 4, enumerated categories']],[.12,.43,.45])
p.h('Rules that prevent an inconsistent search')
p.b('There are seven continuous coordinates and one categorical integer coordinate. Curves are determined by their fitted baseline fields plus the stated perturbations; they are not infinite extra inputs.')
p.b('Outside diameter and total height must fit D_out,max and H_total,max. A reference D inside its range does not guarantee the blade edges fit.')
p.b('Phi0 must be nonzero for this parameterization. If the original wrap reverses locally, resolve that geometry before imposing a monotonic-wrap rule.')
p.h('Fixed scope, rather than a sensitivity conclusion')
p.p('For this campaign, preserve the measured airfoil, normalized baseline section variation, material specifications and construction rule. Airfoil families or additional coefficients require a separately versioned expanded study. They are not declared unimportant.')
p.save()

# 05
p=Page(5,'Geometry equations and baseline fidelity')
p.p('Extract stations s = z/H in [0,1]. From native CAD obtain normalized radial profile g_r(s), normalized chord profile g_c(s), wrap profile f0(s), pitch profile beta0(s), airfoil coordinates and section-frame orientation.')
p.eq(r'$r(s)=\frac{D}{2}g_r(s),\quad g_r(s_{ref})=1,\quad \bar c=\sigma D/N$')
p.eq(r'$c(s)=\bar c\,\frac{g_c(s)[1+\tau(2s-1)]}{\int_0^1g_c(u)[1+\tau(2u-1)]\,du}$',size=11.5)
p.eq(r'$\theta_k(s)=\theta_{start}+2\pi k/N+h\Phi[f_0(s)+a s(1-s)]$')
p.eq(r'$\beta(s)=\beta_0(s)+[\beta-\beta_0(s_{ref})]$')
p.p('Here h = +1 or -1 is fixed baseline handedness, f0(0)=0 and f0(1)=1. The correction a*s*(1-s) preserves both wrap endpoints. Chord normalization preserves the requested mean chord even when the baseline is tapered.')
p.eq(r'$\mathbf{x}_k(s)=[r(s)\cos\theta_k(s),\ r(s)\sin\theta_k(s),\ Hs]$')
p.eq(r'$\mathbf{X}(s,\xi)=\mathbf{x}_k(s)+c(s)[(u(\xi)-u_p)\mathbf{e}_c(s)+v(\xi)\mathbf{e}_t(s)]$',size=10.5)
p.p('The normalized airfoil uses coordinates u,v and a measured pitch-axis fraction u_p. Build section frames e_c,e_t by preserving the measured baseline section tilt, rotating with blade azimuth and applying the local pitch change. Use the same frame routine in CAD and aerodynamic adapters.')
p.h('The non-negotiable reconstruction test')
p.p('At D0,H0,sigma0,Phi0,beta0,tau=0,a=0,N0, reproduce the baseline within fitting tolerances. Start with 21 span stations and refine until convergence. Do not substitute horizontal slices for true section planes without checking the original loft.')
p.p('Use SciPy spline/least-squares fitting. RK4 is not a geometry-fitting tool. If this compact representation cannot reproduce the baseline, improve the fitted baseline fields before optimizing.',size=9.5)
p.save()

# 06
p=Page(6,'Dependencies, supports and mass')
p.table(['Derived output','Rule'],[['Radius and blade spacing','R = D/2; blade spacing = 2*pi/N.'],['Mean chord','c_mean = sigma*D/N. N and sigma remain independent; c_mean is derived.'],['Attachment heights','z_i = f_i*H, with baseline height fractions f_i retained.'],['Arm endpoints','Follow the blade attachment chord fraction in the same section frame at z_i. Regenerate arm length/orientation and verify joints.'],['Reference area','For the declared axisymmetric variable-radius sweep: A_ref = integral_0^H 2*r(z) dz. Use D*H only when g_r=1.'],['Full envelope','Compute from all blade/support vertices or exact B-rep extrema about the shaft. Record both reference and outside dimensions.'],['Mass / inertia','Integrate actual solid/shell material distribution; do not apply bulk composite density to a solid exterior if the intended blade is hollow.']],[.25,.75])
p.eq(r'$m=\int_V\rho_m\,dV,\qquad I_z=\int_V\rho_m r_\perp^2\,dV$')
p.h('Material and construction release gate')
p.p('Choose an exact material/property source per component group. Define shell thickness, shaft wall thickness and any spar/layup. These are fixed construction inputs for this campaign; they must support structural checks. Fibreglass is a material family, not a complete laminate specification.')
p.h('What is not an optimizer input')
p.p('No independent radius, chord, blade spacing, swept area or mass target is added. Operating speeds follow the declared control policy. No arbitrary mass cap applies. Report mass and inertia for every CAD-resolved candidate.')
p.save()

# 07
p=Page(7,'Programs and implementation status')
p.p('The module names below are proposed software contracts, not files claimed to exist. Implement a Python package named vawt_pipeline. Pin dependency versions and backend settings after the pilot.')
p.table(['Module / program','Specific responsibility','Status'],[['schema.py / Python','Validate units, bounds, enums and required configuration; canonical design hash.','Planned'],['geometry.py / NumPy, SciPy','Fit baseline fields; evaluate sections; derive arms and metrics.','Planned'],['cad_adapter.py / SolidWorks API','Create native analysis copies and STEP exports; rebuild and report CAD errors.','Planned for helical rotor'],['geometry_checks.py / OCCT','BRepCheck_Analyzer, Boolean intersections and BRepExtrema_DistShapeShape.','OCP binding not installed'],['dms.py and ac.py / Python','Documented VAWT DMS/AC implementations; compare against QBlade reference cases.','Not implemented'],['wake_adapter.py / QBlade','Supported 3D unsteady lifting-line/free-wake runs and history export.','Edition/automation gate'],['cfd_adapter.py / ANSYS Fluent','Transient rotating-domain runs via supported journals or PyFluent; export histories.','License/backend gate'],['metrics.py / NumPy','Converged windows, objectives, constraints and units.','Planned'],['sampling.py / SciPy + SALib','LHS, Morris trajectories, sensitivity analysis and freeze log.','SALib not installed'],['optimizer.py / BoTorch + GPyTorch','GP fitting, categorical N, acquisition, batches and stopping.','BoTorch not installed'],['registry.py / SQLite + JSON','Cache, run states, train/test roles, provenance and audit trail.','Planned']],[.31,.51,.18],size=7.8)
p.p('Installed-package observations: NumPy/SciPy/Matplotlib/PyTorch are available. This is not proof of compatibility with the intended optimization stack. The existing straight-blade generator and verified CAD record are the actual reusable project assets.',size=9)
p.save()

# 08
p=Page(8,'Geometry validation: exact tests')
p.table(['Test / responsible program','Proposed acceptance rule'],[['Input schema / schema.py','Finite values; units convert to SI; N in pilot set; every continuous input inside the versioned bounds.'],['Baseline fit / geometry.py','Maximum surface error <= min(0.1 mm, 0.2% of baseline mean chord); RMS <= half that limit. Study default, to confirm by refinement.'],['Sections / geometry_checks.py','Closed non-self-intersecting profiles; c(s)>0; positive denominator; valid local frames; no unintended wrap reversal.'],['Native CAD / SolidWorks','Rebuild without errors; intended body count and connections; volumes positive. Record API status and document version.'],['Solid validity / OCCT','Read STEP; BRepCheck_Analyzer.IsValid() true. This is B-rep validity, not proof of aerodynamic or structural correctness [5].'],['Interference / OCCT','Boolean common identifies unintended overlapping volume; intended connection bodies are explicitly whitelisted and united in fluid-geometry copies.'],['Distance / OCCT','Minimum distances exceed configured clearance plus geometric tolerance. Apply declared support simplifications explicitly.'],['Envelope / geometry_checks.py','Exact/sampled extrema agree under refinement and fit D_out,max and H_total,max.'],['Export consistency / cad_adapter.py','CAD and section models agree within fit tolerance; topology and dimensions do not change unexpectedly after STEP round trip.']],[.34,.66],size=8)
p.h('Tolerance and motion rules')
p.p('Begin with a numerical Boolean/distance tolerance of 1e-5*D_out,max, then check sensitivity. This is not a running clearance. Real clearance limits require a physical value. Start collision sampling at 5-degree azimuth increments, refine suspicious intervals; do not describe a sampled sweep as a continuous proof.')
p.p('Known shaft/bore coincidence needs a deliberate bearing-region CFD simplification. Gate it before fluid meshing. Never erase intended connections just to achieve a zero-interference report.',size=9.5)
p.save()

# 09
p=Page(9,'Flowchart B: one generated design')
ax=flowaxes(p,bottom=.15,height=.67)
node(ax,.05,.86,.62,.09,'Parameter proposal + design hash')
node(ax,.05,.69,.62,.09,'Generate sections; regenerate CAD when required')
node(ax,.11,.48,.50,.13,'Geometry and schema\nvalid?',decision=True)
node(ax,.76,.50,.20,.12,'Reject + log\nreason',color=GOLD)
node(ax,.05,.31,.62,.09,'Run cached or new low-cost operating cases')
node(ax,.05,.14,.62,.09,'Unsteady promotion, if required by campaign role')
node(ax,.76,.15,.20,.15,'Run failure:\nretry / flag,\nnever zero',color=GOLD)
arrow(ax,(.36,.86),(.36,.78));arrow(ax,(.36,.69),(.36,.61));arrow(ax,(.61,.545),(.75,.56),'No',GOLD)
arrow(ax,(.36,.48),(.36,.40),'Yes');arrow(ax,(.36,.31),(.36,.23));arrow(ax,(.67,.185),(.75,.22),color=GOLD)
ax.text(.05,.035,'Complete metrics + validity evidence go to the registry.\nOnly eligible development results update the surrogate.',fontsize=10,color=TEAL)
p.y=.135;p.p('A candidate with only power estimates can improve the energy model. It cannot be treated as an observed two-objective Pareto point until a credible ripple result also exists. Missing data are null with an explicit status, not fabricated labels.',size=9,width=111)
p.save()

# 10
p=Page(10,'Airfoil data and evaluator validation')
p.h('Required polar record')
p.p('For every airfoil/section family store the coordinates, Cl and Cd versus angle of attack and Reynolds number, surface condition, transition assumption, source and version. Retain broad-angle extension rules and uncertainty. Interpolate within the supported domain; flag extrapolation.')
p.eq(r'$Re_c=\rho Wc/\mu,\qquad L^\prime=\frac{1}{2}\rho W^2cC_l,\quad D^\prime=\frac{1}{2}\rho W^2cC_d$')
p.p('Relative speed W includes rotation and induction. The section forces are transformed using the same geometry frame and sign convention as the generator. Integrate spanwise forces and their shaft-axis moments, including the correct slanted-span measure.')
p.h('Validation sequence for dms.py and ac.py')
p.b('Verify units, force signs, torque arm and P=Q*omega consistency on deterministic test cases.')
p.b('Refine span/azimuth grids and induction convergence tolerances. Compare the same rotor/settings with a QBlade reference calculation [1].')
p.b('Compare Cp and available load information with published experimental benchmarks. Record geometric and Reynolds-number mismatches.')
p.b('Test alternate credible polars and enabled corrections. Record error by regime rather than one universal accuracy number.')
p.h('Acceptance targets: proposed, not achieved')
p.p('For numerical refinement, require changes below 1% in mean power and 3% in ripple where those metrics are available. For benchmark comparisons, require no unexplained sign/ranking failures and declare metric-specific error envelopes. If errors exceed the gains being sought, revise the model or narrow its valid domain.')
p.p('Python DMS/AC solvers do not exist yet. No broad campaign is released merely because a script returns numbers. QBlade provides a comparison backend, not a replacement for experimental validation.',size=9.5)
p.save()

# 11
p=Page(11,'Evaluator contracts and valid outputs')
p.table(['Evaluator','Input and outputs','Release condition'],[['Python corrected DMS','Sections + polars + U/omega; mean Cp/power/torque and supported loads.','Unit, convergence and benchmark checks pass.'],['Python actuator cylinder','Same convention and matched cases; second mean-performance estimate.','Independent implementation checks; no assumed accuracy ranking.'],['QBlade 3D unsteady wake','Geometry + polars + inflow + motion; Q(t), forces, mean power and credible ripple.','Installed edition supports required VAWT physics, import/export and repeatable execution.'],['ANSYS Fluent transient CFD','Watertight fluid geometry, rotating/stationary domains, mesh and settings; converged torque/force histories.','License works; mesh, time step, domain and averaging checks pass.'],['ANSYS Mechanical','Construction, material properties, constraints and transferred loads; stress/deflection/modes.','Property data and supports defined; structural numerical checks pass.']],[.25,.45,.30],size=8)
p.h('Mandatory capability gate')
p.p('QBlade documentation identifies DMS/AC as steady analysis [1]. Such results are not automatically time-resolved torque-ripple evidence. The selected unsteady backend must be demonstrated on this helical geometry before two-objective Bayesian optimization begins.')
p.p('Do not invent QBlade command-line flags or assume an edition exposes a batch API. Prove the installed supported import/run/export route during the pilot. If the unsteady adapter is unavailable, pause the ripple objective; do not silently replace it with a steady proxy.')
p.h('Section-to-solid consistency')
p.p('Full SolidWorks models are not required for every inexpensive operating case. Generate one mathematical geometry per design; perform full CAD validation for the baseline, pilot/extreme cases and every Bayesian proposal before promotion. Final CFD geometry always passes the exact solid checks.')
p.save()

# 12
p=Page(12,'A fixed operating protocol')
p.p('The values on this page are adopted nominal pilot conditions, not site measurements. Freeze them before comparisons. A later change creates a new scenario version and requires comparable baseline re-evaluation.')
p.table(['Setting','Nominal study default'],[['Screening wind speeds','U = 4, 6 and 8 m/s.'],['TSR sweep','lambda = 0.5, 1, 1.5, 2, 2.5, 3, 3.5 and 4: eight values.'],['Low-cost case count','3 winds * 8 TSR = 24 operating cases per geometry per evaluator.'],['Unsteady cases','At each wind, lambda = 1.5 and 2: six conditions per promoted geometry.'],['Declared operating policy','lambda_command = 2 over this three-point study; reject speed-limit violations.'],['Energy durations','One hour at each wind: a three-hour scenario, not annual energy production.'],['Air properties','rho = 1.225 kg/m^3; dynamic viscosity mu = 1.81e-5 Pa*s; nominal values.'],['Inflow / CFD pilot','Uniform wind; turbulence intensity 5%; length scale 0.1*D_out,max; sensitivity checks before final acceptance.'],['Sign / support policy','Fixed rotation handedness and azimuth reference; include the same supported shaft/arm/stand geometry and boundary simplifications.']],[.30,.70])
p.eq(r'$\omega=\lambda U/(D/2),\qquad RPM=60\omega/(2\pi)$')
p.p('Speed and load limits remain physical release inputs. If the Cp peak lies at the TSR-grid boundary, extend the grid for all relevant comparison designs and version the protocol. Do not cherry-pick a favorable grid per candidate.')
p.p('A future optimized controller is a separate co-design study. This campaign compares geometry under the same declared policy, preventing ideal RPM selection from becoming an undeclared extra optimizer variable.',size=9.5)
p.save()

# 13
p=Page(13,'Objective and constraint equations')
p.eq(r'$P_j=\overline{Q}_j\omega_j,\quad C_{P,j}=P_j/(\frac{1}{2}\rho A_{ref}U_j^3)$')
p.eq(r'$E_{3h}=\sum_{j=1}^{3}P(U_j,\lambda=2)\,(1\ {\rm h})$')
p.eq(r'$R_{Q,j,\lambda}=\sqrt{\overline{[Q(t)-\overline{Q}]^2}}$')
p.eq(r'$J_Q=\frac{1}{6}\sum_{j=1}^{3}\sum_{\lambda\in\{1.5,2\}}R_{Q,j,\lambda}$')
p.p('E is in Wh when P is in W and the durations are hours. J_Q is in N*m. Use the same stationary/converged averaging rule for every case. For variable-speed extensions, average instantaneous Q(t)*omega(t), rather than multiplying separate means.')
p.table(['Constraint','Function g <= 0 means feasible'],[['Outside envelope','g_D = D_out - D_out,max; g_H = H_total - H_total,max.'],['Clearance','g_c = c_required - d_min, including a deflection allowance when available.'],['Maximum speed','g_omega = max_case omega - omega_max.'],['Stress / deflection','g_s = stress_max/stress_allow - 1; g_d = displacement_max/displacement_allow - 1.'],['Geometry / validity','Categorical PASS required for closure, connections, solid validity and evaluator applicability.']],[.28,.72])
p.h('Reporting rule')
p.p('Maximize E and minimize J_Q without an arbitrary scalar objective weighting. Retain mean power, Cp, peak loads, mass and inertia as diagnostics. A high-Cp smaller rotor is not necessarily the highest-energy use of the working envelope.')
p.p('Physical limits and materials cannot be inferred from external blade shape. Until those checks exist, label results aerodynamic candidates, not structurally feasible products.',size=9.5)
p.save()

# 14
p=Page(14,'The geometry and compute budgets')
p.table(['Allocation','Nominal count','Accounting rule'],[['Morris locations','240','10 trajectories * (7+1) * 3 N families.'],['Initial exploration','240 minimum','Top up LHS so initial development set reaches 480 unique valid geometries; baseline/pilot included.'],['Bayesian additions','180','15 batches of 12 unique designs.'],['Sealed validation','60','20 per N; no fitting, sensitivity, bound tuning or optimizer selection.'],['Checkpoint total','720','660 development + 60 sealed. Duplicates cached; failed attempts logged separately.'],['Expansion ceiling','2,000','A planning ceiling, released at checkpoints, not a coverage guarantee.']],[.28,.16,.56],size=8)
p.h('Cost of actually supporting both objectives')
p.table(['Tier','Cases','Illustrative time'],[['DMS + AC','720 * 24 * 2 = 34,560','5 s/run: 48 serial hours'],['Unsteady wake','(72 initial + 180 BO + 60 sealed) * 6 = 1,872','5 min/run: 156 serial hours'],['Final CFD','(baseline + 4 finalists) * 6 = 30','10-40 h/run: 300-1,200 hours']],[.23,.43,.34],size=8)
p.p('Combined illustrative compute: 504-1,404 serial hours, excluding setup, failed runs, numerical studies and structural checks. These are assumed elapsed runtimes at fixed resources, not core-hours and not measured timings. Pilot measurements replace them.')
p.h('Why this revises earlier estimates')
p.p('A small wake subset cannot magically provide observed ripple labels for every Bayesian proposal. This plan pays for unsteady histories on all 180 Bayesian designs. Similarly, 15 CFD points do not cover both objectives at six conditions for five geometries; full coverage requires 30.')
p.save()

# 15
p=Page(15,'Flowchart C: promotion and data roles')
ax=flowaxes(p,bottom=.19,height=.61)
node(ax,.06,.81,.88,.12,'480 initial development geometries\nDMS + AC at 24 operating cases')
node(ax,.06,.53,.38,.15,'408 power-only designs\nEnergy model data')
node(ax,.56,.53,.38,.15,'72 paired designs\n6 unsteady cases each')
arrow(ax,(.28,.81),(.25,.69));arrow(ax,(.72,.81),(.75,.69))
node(ax,.22,.28,.56,.13,'Every Bayesian proposal\nLow-cost + six-case unsteady evaluation')
arrow(ax,(.75,.53),(.60,.42));arrow(ax,(.25,.53),(.40,.42))
node(ax,.05,.03,.40,.14,'60 sealed validation designs\nLow-cost + unsteady\nNO model updates',color=GOLD)
node(ax,.56,.03,.38,.14,'Four finalists + baseline\nCFD after model freeze')
arrow(ax,(.50,.28),(.75,.18))
p.y=.16;p.p('Choose the 72 initial paired designs as 24 per N, covering the baseline, space-filling diversity, geometric boundaries and model disagreement. Do not select only apparent winners. Add more existing geometries to the unsteady tier if ripple validation is inadequate; log the extra compute.',size=9.5,width=103)
p.save()

# 16
p=Page(16,'Sensitivity and reversible reduction')
p.eq(r'$EE_i^{(r)}=[f(\mathbf{x}+\Delta\mathbf{e}_i)-f(\mathbf{x})]/\Delta$')
p.eq(r'$\mu_i^*=\frac{1}{r}\sum_{r}|EE_i^{(r)}|,\quad S_{T_i}=1-\frac{{\rm Var}(\mathbb{E}[f|X_{-i}])}{{\rm Var}(f)}$')
p.p('Normalize independent inputs to [0,1]. Run SALib Morris with seven factors, four grid levels and ten retained trajectories per N [3]. Preserve complete trajectories. Reject/regenerate infeasible trajectories rather than replacing individual points and breaking their elementary effects.')
p.h('Energy and ripple require different evidence')
p.p('Morris power screening is available from the low-cost data. The 72 paired wake designs give initial ripple evidence through validated surrogate/perturbation analysis, not automatically a complete Morris ripple design. If a proposed freeze depends on ripple, evaluate the required paired perturbations or complete trajectories first; fund these explicitly.')
p.h('A freeze is allowed only when all conditions hold')
p.b('Across the declared domain, the effect is practically small for E, J_Q and all active constraints, including uncertainty and interactions.')
p.b('The evaluator includes the relevant physics. An omitted arm drag term or missing 3D wake effect cannot support an insignificance claim.')
p.b('New perturbation cases confirm that freezing changes outputs by less than the declared practical tolerances: 1% baseline E and 5% baseline J_Q, subject to smaller numerical errors.')
p.b('Store parameter, range, fixed value, evidence IDs, confidence, model version and reopening trigger. Recheck around finalists.')
p.p('Sobol estimators require a compatible sample design. Dependent inputs and feasible-region filtering invalidate a naive independent-input interpretation. Do not use input PCA to rank aerodynamic influence.',size=9.5)
p.save()

# 17
p=Page(17,'Calibration and leakage prevention')
p.eq(r'$\widehat P=\sum_m w_m(P_m-b_m),\quad w_m\geq0,\quad\sum_m w_m=1$')
p.h('A specific first calibration model')
p.p('At matched operating points in the development data, estimate simple regime-level power biases and nonnegative regularized DMS/AC weights against credible benchmarks and the unsteady reference model. Fit no geometry-dependent weighting until independent errors justify it. The reference model is not experimental truth.')
p.p('Ripple targets come from validated unsteady histories. DMS/AC mean power outputs receive no ripple weight. Calibrating power does not validate rotor inertia, structural loads or startup.')
p.table(['Data role','Permitted use'],[['Development train','Fit geometry bounds already declared, surrogates and calibration parameters; retain lineage.'],['Development validation folds','Select model complexity and assess GP/ensemble generalization. Split by geometry, not random rows of the same geometry.'],['Sealed 60 designs','Audit the frozen model once. Never fit weights, freeze variables, adjust bounds or choose acquisition settings using their outcomes.'],['Final CFD','Verify the precommitted finalist shortlist. If reused for refitting, relabel as development and obtain new independent checks.']],[.29,.71])
p.h('Uncertainty record')
p.p('Separate numerical resolution error, input/polar uncertainty, surrogate predictive uncertainty and model discrepancy. Shared polars correlate evaluator errors. For fixed linear weights, w^T*Sigma*w is the residual covariance contribution; it is not the entire uncertainty budget.')
p.p('Missing or invalid predictions are excluded with a reason and an applicability flag. Renormalizing remaining weights alone does not establish credibility in a new regime.',size=9.5)
p.save()

# 18
p=Page(18,'What the Bayesian model learns')
p.p('Create two GP outputs: F1 = E/E_scale and F2 = -J_Q/Q_scale, so both are maximized. Set positive scales from the baseline; if a baseline metric is near zero, declare a fixed nonzero engineering scale before fitting.')
p.eq(r'$f(\mathbf{z})\sim GP(m(\mathbf{z}),k(\mathbf{z},\mathbf{z}^\prime))$')
p.eq(r'$\mu_* = m_*+K_{*X}(K_{XX}+\Sigma_n)^{-1}(\mathbf{y}-\mathbf{m}_X)$',size=11.5)
p.eq(r'$\Sigma_* = K_{**}-K_{*X}(K_{XX}+\Sigma_n)^{-1}K_{X*}$',size=11.5)
p.p('Use a Matérn-5/2 ARD continuous kernel as a starting choice, with a categorical treatment for N. Standardize outcomes using training data only. Fit hyperparameters by marginal likelihood, record fit diagnostics and use multiple fit initializations if necessary.')
p.h('Specific BoTorch implementation contract')
p.table(['Component','Proposed use'],[['MixedSingleTaskGP','One model per objective, categorical dimension for N; continuous inputs normalized externally to [0,1].'],['ModelListGP','Combine objective models with unequal training sets. Energy can use power-only rows; ripple uses credible paired rows.'],['Observation variance','Estimate numerical variance from refinement/replicate checks; retain a small numerical floor. Do not label all model bias as random observation noise.'],['X_baseline','Use development designs with both credible objective outputs for the observed Pareto baseline. No sealed test cases.'],['Prediction checks','Geometry-grouped validation, learning curves, interval coverage and uncertainty at boundaries.']],[.29,.71])
p.p('The GP predicts the defined model-based objectives, not guaranteed physical truth. If ripple data are insufficient for reliable predictions, promote more existing designs before trusting multi-objective optimization.',size=9.5)
p.save()

# 19
p=Page(19,'How the next parameters are chosen')
p.p('qLogNEHVI is a numerically stabilized acquisition function for noisy batch Pareto improvement [2]. It seeks useful information and objective gains under the fitted probabilistic model. It does not solve the flow equations or certify an optimum.')
p.eq(r'$\mathcal{P}=\{\mathbf{f}(\mathbf{x}):\mathbf{x}\ {\rm feasible,\ nondominated}\}$')
p.eq(r'$HV(\mathcal{P};\mathbf{r})={\rm volume}\!\left(\bigcup_{\mathbf{f}\in\mathcal{P}}[\mathbf{r},\mathbf{f}]\right)$',size=11)
p.eq(r'$\alpha(X)=\mathbb{E}[HV(\mathcal{P}\cup\mathbf{f}(X);\mathbf{r})-HV(\mathcal{P};\mathbf{r})]$',size=10.8)
p.h('Selection procedure for a batch of 12')
p.b('Construct the acquisition from posterior samples, outcome constraints and the paired development baseline. Keep pending jobs marked so asynchronous proposals do not duplicate them.')
p.b('Enumerate N=2,3,4. Optimize the seven continuous acquisition coordinates with multistart searches. Select a diverse joint/sequential batch using pending points.')
p.b('Use 128 Monte Carlo samples, 256 raw initialization points and 20 restarts as pilot settings. Increase these if proposed optima are unstable across acquisition seeds.')
p.b('Reject deterministic geometry violations and cached duplicates. Replace them through acquisition search, not by silently clipping coordinates.')
p.h('Progress must use a fixed coordinate system')
p.p('After the initial paired pilot, set a reference point worse than the observed normalized Pareto set by a declared margin (20% of each initial objective range, with a nonzero minimum). Freeze scales and reference point for progress comparisons. Inspect candidates outside this box rather than changing the metric every iteration.')
p.p('Solver derivatives are not required. Gradients of the GP acquisition may be used internally. The method is model-based optimization around black-box physical evaluators.',size=9.5)
p.save()

# 20
p=Page(20,'Flowchart D: the Bayesian loop')
ax=flowaxes(p,bottom=.14,height=.68)
node(ax,.18,.87,.64,.08,'Fit calibration + objective / constraint GPs')
node(ax,.18,.73,.64,.08,'qLogNEHVI proposes 12 parameter vectors')
node(ax,.18,.59,.64,.08,'Geometry generation + deterministic gates')
node(ax,.18,.45,.64,.08,'DMS / AC + six-case unsteady evaluations')
node(ax,.18,.31,.64,.08,'Numerical checks; compute metrics; update registry')
node(ax,.25,.12,.50,.13,'Stopping criteria\nsatisfied?',decision=True)
for a,b in [(.87,.81),(.73,.67),(.59,.53),(.45,.39),(.31,.25)]:arrow(ax,(.50,a),(.50,b))
arrow(ax,(.25,.185),(.07,.185),'No')
ax.plot([.07,.07,.18],[.185,.91,.91],color=TEAL,lw=1.2)
arrow(ax,(.75,.185),(.94,.185),'Yes')
ax.text(.80,.06,'Freeze campaign\nand verify finalists',fontsize=9,color=TEAL)
p.y=.135;p.p('One Bayesian iteration means one batch plus its model evaluations and update. Fifteen nominal iterations add 180 designs. A proposal is not an optimized result until the actual evaluators confirm it.',size=9,width=111)
p.save()

# 21
p=Page(21,'Constraints, failures and state transitions')
p.table(['State','Required handling'],[['PROPOSED','Canonical inputs and provenance exist. Check cache before generation.'],['GEOMETRY_PASS / FAIL','Failed geometry is not aerodynamic data. Record violated constraint and diagnostics; repair only as a new version.'],['RUNNING / PENDING','Record evaluator, resources, start time and deterministic settings. Protect against duplicate launches.'],['NUMERICAL_FAIL','Retry once with documented stricter settings where appropriate. Keep both attempts. No silent replacement with zero power.'],['OUT_OF_DOMAIN','Flag polar, geometry or model-applicability violation. Restrict selection or obtain a valid evaluator.'],['POWER_ONLY','Eligible for supported energy-model training; ripple remains null.'],['PAIRED_VALID','Both objectives and required constraints supported; eligible for development Pareto comparisons.'],['SEALED_VALIDATION','Results stored separately; freeze models before unblinding.'],['VERIFIED_FINALIST','Higher-fidelity and applicable physical checks documented; scope of verification stated.']],[.28,.72])
p.h('Known constraints versus learned constraints')
p.p('Apply exact input/envelope/geometry checks directly. For expensive outcome constraints, fit a GP to a signed residual g(x), feasible when g<=0. Estimate feasibility probability from its posterior. Use a provisional 95% feasibility threshold for finalist promotion, then verify the actual physical constraints.')
p.p('A missing structural result is unknown, not passed. Under an aerodynamic-only release, the optimizer can rank aerodynamic candidates but cannot certify stress, deflection or resonance limits. Report that scope explicitly.')
p.h('Balance between blade-count families')
p.p('Initial datasets cover all three N families. In the first three Bayesian batches reserve at least two designs per family per batch; allocate the rest by acquisition. Thereafter retain periodic exploration if a family remains uncertain. This prevents an early inaccurate model from eliminating a family.')
p.save()

# 22
p=Page(22,'Stopping and expansion rules')
p.h('A 720-design checkpoint, not a proof of sufficiency')
p.p('Complete the 480-design initial set, up to 15 Bayesian batches, and the sealed audit. Expand only when learning curves, model disagreement or Pareto progress justify more work. Checkpoints are 720, 1,200 and 2,000 total scheduled unique geometries; stop sooner if evidence supports it.')
p.table(['Condition','Specific proposed decision rule'],[['Hard budget','Stop new proposals at the agreed runtime/resource cap or geometry ceiling. Finish or explicitly cancel pending work; retain all results.'],['Observed plateau','For three consecutive complete batches, feasible hypervolume gain <1% of the fixed pre-window hypervolume, with an absolute floor when HV is near zero.'],['Small expected gain','Maximum estimated next-batch HVI <0.5% of the same reference HV; check with multiple acquisition seeds and MC uncertainty.'],['Practical resolution','No confirmed candidate offers >=1% baseline energy gain or >=5% baseline ripple reduction at acceptable trade-offs; numerical/model uncertainty must be smaller.'],['Trust gate','Development validation, boundary coverage and frozen-parameter perturbations pass. A plateau from a poor surrogate is not convergence.'],['Uncertainty blocks ranking','Pause optimization and improve data/model fidelity rather than announce success.']],[.28,.72],size=8)
p.h('How expansion changes the budget')
p.p('Additional Bayesian designs receive the same low-cost and six-case unsteady protocol. At the illustrative runtimes, each adds 48*5 s + 6*5 min = 34 minutes, before CAD and checks. An extra 1,280 designs therefore adds about 725 serial hours. Re-measure costs rather than extrapolating blindly.')
p.p('Do not use the sealed 60 to repeatedly tune stopping rules. If an audit leads to redesign, relabel those data as development and reserve a fresh independent audit within the new campaign budget.',size=9.5)
p.save()

# 23
p=Page(23,'Higher-fidelity and structural verification')
p.h('Fluent protocol for the baseline and four candidates')
p.p('Prepare watertight rotor and stationary fluid boundaries in an analysis copy. Resolve intended joints and the shaft/support interface. Construct stationary air and rotating subdomains with a transient sliding interface; verify units, shaft axis and rotation direction.')
p.table(['Check','Pilot setting and acceptance'],[['Domain extent','Start 5 outside diameters upstream/laterally and 10 downstream; refine extent to quantify blockage/wake influence. Study default, not a universal rule.'],['Turbulence / walls','Start URANS k-omega SST with documented near-wall treatment and inflation layers; assess suitability for Reynolds number and transition sensitivity.'],['Mesh','Use at least three systematically refined meshes on representative cases; preserve boundary conditions. Check power and ripple changes.'],['Azimuth time step','Start delta_theta=1 degree; delta_t=delta_theta/omega. Compare 0.5 and 0.25 degrees on representative cases.'],['Periodic convergence','Compare consecutive revolution means and ripple; require <1% power and <3% ripple change over three successive checks, then average at least three revolutions.'],['Final case set','Three winds * two TSR = six conditions per geometry. Five geometries give 30 CFD cases, excluding refinement studies.']],[.28,.72],size=8)
p.h('Structural checks use the same declared construction')
p.p('Transfer credible peak/cyclic loads to ANSYS Mechanical; include gravity and rotational centrifugal loads. Check stress, deflection and operating excitation versus natural modes. Property data, supports, allowable values and safety factors are required release inputs.')
p.p('CFD is not experimental truth. Compare against benchmarks and quantify numerical/input uncertainty. If final ranking reverses, report it and reopen the campaign only with new versioning and independent checks.',size=9.5)
p.save()

# 24
p=Page(24,'Finalists and the final engineering choice')
p.table(['Selection stage','Count and rule'],[['Intermediate shortlist','6-10 designs from the development Pareto set and uncertain alternatives. These are existing geometries, not automatically new samples.'],['CFD finalist shortlist','Four distinct candidates plus baseline. Select before final CFD: energy leader, low-ripple candidate, compromise and robust alternative.'],['Low-ripple eligibility','For this study require predicted scenario energy >= baseline energy; otherwise a nearly inactive rotor could win on ripple alone. Verify this rule with real evaluations.'],['Final presentation roles','Three roles: highest credible energy, eligible lowest ripple and justified compromise. One geometry can fill multiple roles.'],['Chosen design','Select using declared application preferences after presenting trade-offs; a Pareto knee is evidence of a compromise, not a universal winner.']],[.29,.71])
p.h('What must accompany every claimed improvement')
p.b('Actual baseline and candidate metrics under the same wind, control, geometry/support and numerical conventions.')
p.b('Absolute and relative gains, with dimensional units and the uncertainty needed to interpret them. Avoid percentages with a near-zero baseline.')
p.b('Clearance/physical check status, mass, inertia, peak loads, valid operating range and limitations.')
p.b('Parameter JSON, native CAD, STEP, geometry reports, solver settings, histories, model versions and source data IDs.')
p.h('Permitted conclusion')
p.p('A design improved the declared objectives within the searched domain and tested conditions. This does not establish a global optimum, measured electrical yield, self-starting capability or physical prototype performance.')
p.save()

# 25
p=Page(25,'Data schema and an example candidate')
p.table(['Table / primary key','Required fields'],[['designs / design_id','hash; D,H,sigma,Phi,beta,tau,a,N; generator and baseline versions; train/test role.'],['geometry_checks / check_id','design ID; fit/envelope/distance metrics; body validity; PASS/FAIL and diagnostic paths.'],['cases / case_id','design ID; U,lambda,omega,rho,mu; scenario version and inflow settings.'],['runs / run_id','case/evaluator/version; settings and polar hashes; runtime, convergence, flags and history path.'],['objectives / result_id','design ID; E_Wh,JQ_Nm; source run IDs; uncertainty and eligibility tier.'],['models / model_id','training IDs, calibration version, GP settings, seeds, scaling and reference point.'],['decisions / decision_id','batch/acquisition value, selection reason, constraints, freeze log and stop evidence.']],[.29,.71],size=8)
p.h('Illustrative values only - not measured baseline dimensions')
p.code('''design_id: D0042
inputs: {D_m: 0.25, H_m: 0.38, sigma: 0.90,
         Phi_rad: 1.571, beta_rad: 0.0,
         tau: 0.10, a: 0.20, N: 3}
derived: {R_m: 0.125, c_mean_m: 0.075}
case: {U_m_s: 6.0, lambda: 2.0,
       omega_rad_s: 96.0, RPM: 916.7}
results: {E_Wh: null, JQ_Nm: null}
state: GEOMETRY_CHECK_PENDING''')
p.p('The example is not a recommended rotor or a predicted result. Finite baseline-relative bounds, RPM limits and structural feasibility still determine whether it is admitted. Keep zero, null, unsupported, failed and out-of-domain as different states.',size=9.5)
p.save()

# 26
p=Page(26,'The orchestration program contract')
p.p('The following is implementation pseudocode. It defines what the proposed runner must do; the package and commands are not yet executable project tools.')
p.code('''load_and_validate_config()
baseline = extract_and_fit_native_cad()
assert baseline_reconstruction_passes(baseline)
verify_solver_contracts_and_benchmarks()
initial, sealed = sample_with_fixed_roles()
for x in initial:
    check_and_evaluate_low_cost(x)
promote_72_diverse_initial_designs_to_unsteady()
assert development_validation_is_adequate()
for batch_id in range(15):
    power_model, ripple_model = fit_development_GPs()
    Xnew = propose_qLogNEHVI(q=12, enumerate_N=True)
    for x in Xnew:
        require_geometry_pass(x)
        run_DMS_AC(x, cases=24)
        run_unsteady(x, cases=6)
        validate_and_store_metrics(x)
    if trusted_stopping_gate(): break
freeze_model_and_shortlist()
audit_sealed_designs_without_refitting()
run_final_CFD(baseline_plus_4, cases_each=6)
check_structural_scope_and_export_final_evidence()''')
p.h('Reproducibility requirements')
p.p('Use fixed logged random seeds, pinned dependencies and canonical input serialization. Cache by geometry, operating condition, evaluator, polar and settings hashes. Reusing a different mesh or tolerance requires a new run ID.')
p.p('Restart from registry state after interruptions. Store raw outputs before derived metrics. Limit parallel jobs to available RAM, solver resources and license capability; a batch of 12 proposals does not require 12 simultaneous solver jobs.',size=9.5)
p.save()

# 27
p=Page(27,'Milestones and release inputs')
p.table(['Gate','Required deliverable','Release condition'],[['G0: physical definition','Baseline measurements; envelope; material and construction; speed/load/clearance limits.','Required values populated, sourced and versioned.'],['G1: geometry','Fitted baseline; helical generator; section/CAD round-trip reports.','Reconstruction and valid-geometry tests pass.'],['G2: backend pilot','12-24 designs within the initial allowance; benchmark and timing records.','Power and unsteady contracts work; applicability documented.'],['G3: dataset / screening','480 initial designs; 72 paired; sensitivity and freeze evidence.','Development validation supports both objectives.'],['G4: Bayesian search','Up to 15 batches; acquisitions, learning curves, Pareto progress and stop logs.','Trustworthy stop decision or documented expansion.'],['G5: independent audit','60 sealed designs; frozen model performance.','No leakage; deficiencies reported or campaign reopened.'],['G6: final verification','Baseline + four finalists; 30 CFD cases plus numerical/structural studies.','Claims match the verified scope.']],[.20,.43,.37],size=8)
p.h('Physical values that cannot honestly be filled from this conversation')
p.p('D0,H0,sigma0,Phi0,beta0 and baseline section frames; D_out,max and H_total,max; material grades/layup and construction; minimum real clearances; maximum RPM and allowable stresses/deflections. Exact airfoil polar coverage and solver automation/license capability must also be demonstrated.')
p.p('The nominal scenario, relative bounds, sampling counts and algorithm settings are explicit proposal defaults. Missing measurements prevent campaign release, but do not prevent documenting the complete procedure. No score in this report turns an unmeasured value into a fact.',size=9.5)
p.save()

# 28
audit=[
('Baseline evidence and current state',2,4,'Section measurements pending'),
('Eight-variable encoding and bounds',4,4,'Physical bounds need pilot confirmation'),
('Geometry and dependency equations',5,5,'Explicit, baseline-preserving form'),
('Materials, mass and construction',6,4,'Exact specifications not selected'),
('Named software and implementation status',7,4,'Backends not installed/validated'),
('Geometry validation and tolerances',8,4,'Proposed tolerances need convergence check'),
('One-design flow and failure branches',9,5,'PASS/FAIL and missing-output rules'),
('Polar data and physical validation',10,4,'Actual polar dataset pending'),
('Evaluator capabilities and ripple gate',11,5,'No steady-to-ripple substitution'),
('Operating grid and objective definitions',12,4,'Nominal rather than site conditions'),
('Constraints and physical scope',13,5,'Unknown is distinct from passed'),
('Design/run/batch accounting and costs',14,5,'Counts recomputed and explicit'),
('Promotion and independent data roles',15,5,'Paired data funding included'),
('Sensitivity and reversible reduction',16,5,'Interactions and validity gates'),
('Calibration and leakage control',17,5,'Sealed audit excluded from fitting'),
('GP equations and data handling',18,5,'Unequal output data sets handled'),
('Acquisition and parameter proposal',19,5,'Categorical N and constraints explicit'),
('Loop, stopping and expansion',22,5,'Measurable checkpoint rules'),
('CFD / structural verification',23,4,'Licenses and physical checks pending'),
('Final selection and reproducibility',24,5,'Selection roles and deliverables explicit')]
score=sum(a[2] for a in audit)
p=Page(28,'Coverage audit: every requested topic')
p.p('Self-review rubric: 5 = specific, traceable procedure and acceptance evidence; 4 = procedure covered but a physical value, dataset or backend capability remains unverified; 0-3 would indicate a missing or materially incomplete subsection. Coverage is separate from execution readiness.')
p.table(['Subsection','Page','/5'],[[a[0],str(a[1]),str(a[2])] for a in audit],[.77,.12,.11],size=8)
p.p(f'All {len(audit)} subsections are covered. Total specification score: {score}/100. Reasons for deductions and the final review are on page 29.',size=10)
p.save()

# 29
p=Page(29,'Review result and blueprint score')
p.fig.text(.075,.745,f'{score}/100',fontsize=48,color=TEAL,weight='bold')
p.fig.text(.075,.690,'Specification completeness and specificity',fontsize=13,color=NAVY)
p.y=.64
p.h('What the score means')
p.p('All requested topics have a procedure, equations or acceptance gate. The audit scores this specification, not completed software or physical accuracy. It is an internal review.')
p.h('Eight points deducted for real unresolved evidence')
p.p('One point each: unmeasured baseline section data; unconfirmed physical search bounds; unspecified material/construction properties; unproven backend capability; unconfirmed geometry tolerances; missing polar dataset; nominal operating scenario; and unexecuted CFD/structural verification.')
p.h('Consistency fixes applied during this review')
p.b('Seven continuous variables plus one blade-count category replace the ambiguous twelve-input count.')
p.b('480 initial + 180 adaptive + 60 sealed designs reconcile the 720 checkpoint; pilot designs are included, not added twice.')
p.b('Every Bayesian proposal receives credible unsteady ripple labels. The higher compute budget reflects this.')
p.b('Thirty final CFD cases cover six conditions for baseline plus four candidates; an earlier 15-case allowance did not cover that protocol.')
p.b('Calibration, development validation, sealed audit and final verification have distinct data roles.')
p.h('Readiness statement')
p.p('Implementation can begin. Campaign release requires G0-G2: measured inputs, verified geometry and validated pilot evaluators.')
p.save()

# 30
p=Page(30,'Sources and local evidence')
refs=[
('1. QBlade, DMS/AC Analysis Overview','Steady VAWT model capabilities and required inputs.','https://docs.qblade.org/src/user/bem/dms.html'),
('2. BoTorch, acquisition-function API','qLogNEHVI, posterior sampling, constraints and pending points.','https://botorch.readthedocs.io/en/stable/acquisition.html'),
('3. SALib, Morris sampling','Trajectory-based screening and retained-trajectory settings.','https://salib.readthedocs.io/en/stable/api/SALib.sample.morris.html'),
('4. SciPy, LatinHypercube','Stratified marginal sampling; reproducible initial designs.','https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.LatinHypercube.html'),
('5. Open CASCADE, BRepCheck_Analyzer','B-rep shape validity and diagnostic scope.','https://occt3d.com/dev/doc/refman/html/class_b_rep_check___analyzer.html'),
('6. Ferreira et al. (2014), model comparison','Configuration-dependent VAWT model discrepancies. DOI 10.1088/1742-6596/524/1/012125.','https://www.sandia.gov/research/publications/details/comparison-of-aerodynamic-models-for-vertical-axis-wind-turbines-2014-01-01/'),
('7. BoTorch, mixed-variable optimization','Enumerating small discrete combinations while optimizing continuous features.','https://botorch.readthedocs.io/en/v0.17.1/optim.html')]
for title,desc,url in refs:
    p.fig.text(.075,p.y,title,fontsize=9,color=TEAL,weight='bold',va='top',url=url);p.y-=.022
    p.p(desc,size=8.5,width=113)
    p.fig.text(.075,p.y,'Open primary source',fontsize=8,color=TEAL,url=url,va='top');p.y-=.028
p.h('Local records and reproducibility')
p.p('Baseline: output/verified_assembly/VERIFICATION.md and the three native CAD files beside it. Existing implementation: README.md, PARAMETERS.md and generator.py, which describe a separate straight-blade reconstruction. The helical adapters listed in this document are proposed modules.',size=9,width=108)
p.p('Sources accessed 01 November 2026. Study-specific bounds, counts and tolerances are explicit planning decisions, not values claimed by these sources. Flowcharts are procedural diagrams. No plots or numbers in this report are presented as aerodynamic results.',size=9,width=108)
p.save()

assert len(manifest)==TOTAL
assert score==92
pdf.infodict().update(Title='VAWT Implementation Blueprint - Parameters, Validation and Bayesian Optimization',Author='VAWT project',Subject='Thirty-page implementation specification with flowcharts and coverage audit')
pdf.close()
(TMP/'layout_manifest.json').write_text(json.dumps(manifest,indent=2))
(TMP/'coverage_audit.json').write_text(json.dumps({'covered':len(audit),'required':20,'score':score,'audit':audit},indent=2))
print(OUT/'VAWT_implementation_blueprint.pdf')
print(f'Pages: {len(manifest)}. Coverage: 20/20. Specification score: {score}/100.')
