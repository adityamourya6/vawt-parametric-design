from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Flowable
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER
import json, re
ROOT=Path(r'C:\Projects\vertical axis windmill cad generator')
OUT=ROOT/'output/pdf/VAWT_technical_study_guide.pdf'
TMP=ROOT/'tmp/pdfs/study_guide'
TMP.mkdir(parents=True,exist_ok=True)
OUT.parent.mkdir(parents=True,exist_ok=True)
for name,file in [('Arial','arial.ttf'),('Arial-Bold','arialbd.ttf'),('Arial-Italic','ariali.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial-Italic',boldItalic='Arial-Bold')
NAVY=colors.HexColor('#16324F'); BLUE=colors.HexColor('#2E75B6'); INK=colors.HexColor('#243746'); GRAY=colors.HexColor('#5E6D79'); LIGHT=colors.HexColor('#F1F5F8'); LINE=colors.HexColor('#D6DFE7')
PAGE=(595.276,841.89); W=497.276
S={
'body':ParagraphStyle('body',fontName='Arial',fontSize=10.1,leading=14.1,textColor=INK,spaceAfter=8),
'small':ParagraphStyle('small',fontName='Arial',fontSize=8.8,leading=12.2,textColor=GRAY,spaceAfter=6),
'h1':ParagraphStyle('h1',fontName='Arial-Bold',fontSize=21,leading=25,textColor=NAVY,spaceAfter=13,keepWithNext=True),
'h2':ParagraphStyle('h2',fontName='Arial-Bold',fontSize=11.7,leading=15.2,textColor=NAVY,spaceBefore=6,spaceAfter=6,keepWithNext=True),
'eq':ParagraphStyle('eq',fontName='Arial',fontSize=10.2,leading=16,textColor=NAVY,leftIndent=10,rightIndent=7,spaceAfter=8,spaceBefore=3),
'cell':ParagraphStyle('cell',fontName='Arial',fontSize=9.1,leading=12.4,textColor=INK),
'head':ParagraphStyle('head',fontName='Arial-Bold',fontSize=9.1,leading=12.4,textColor=colors.white),
'box':ParagraphStyle('box',fontName='Arial',fontSize=9.6,leading=13.2,textColor=NAVY),
'node':ParagraphStyle('node',fontName='Arial',fontSize=9.5,leading=12.7,textColor=INK,alignment=TA_CENTER)}
story=[];manifest=[]
def clean(t):
    for c in ['\u2011','\u2013','\u2014','\u2212']:t=t.replace(c,'-')
    submap=dict(zip('₀₁₂₃₄₅₆₇₈₉ᵢᵣₖ','0123456789irk'))
    supmap=dict(zip('⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ᵀ','0123456789-+T'))
    t=re.sub('['+''.join(submap)+']+',lambda m:'<sub>'+''.join(submap[c] for c in m.group())+'</sub>',t)
    t=re.sub('['+''.join(supmap)+']+',lambda m:'<super>'+''.join(supmap[c] for c in m.group())+'</super>',t)
    t=re.sub(r'([QP])̄(?:<sub>(.*?)</sub>)?',lambda m:m.group(1)+'<sub>mean'+(','+m.group(2) if m.group(2) else '')+'</sub>',t)
    return t

def p(t,style='body'):return Paragraph(clean(t),S[style])
def add(t):story.append(p(t))
def h(t):story.append(p(t,'h2'))
def eq(t):story.append(p(t,'eq'))
def small(t):story.append(p(t,'small'))
def box(t):
    t=Table([[p(t,'box')]],colWidths=[W]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),LIGHT),('BOX',(0,0),(-1,-1),0.6,LINE),('LEFTPADDING',(0,0),(-1,-1),11),('RIGHTPADDING',(0,0),(-1,-1),11),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10)]));story.extend([t,Spacer(1,9)])
def table(headers,rows,widths=None):
    widths=[W/len(headers)]*len(headers) if widths is None else [W*x/sum(widths) for x in widths]
    data=[[p(str(v),'head') for v in headers]]+[[p(str(v),'cell') for v in row] for row in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),('LINEBELOW',(0,0),(-1,0),0.7,NAVY),('LINEBELOW',(0,1),(-1,-1),0.35,LINE),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));story.extend([t,Spacer(1,10)])
def page(title,kicker='TECHNICAL STUDY GUIDE'):
    if story:story.append(PageBreak())
    manifest.append({'page':len(manifest)+1,'title':title});story.append(p(kicker,'small'));story.append(p(title,'h1'))
class Process(Flowable):
    def __init__(self,nodes,height=41):
        Flowable.__init__(self);self.nodes=nodes;self.bh=height;self.width=W;self.height=len(nodes)*height+(len(nodes)-1)*16+4
    def draw(self):
        c=self.canv;bw=W-46;x=23;y=self.height-self.bh
        for i,txt in enumerate(self.nodes):
            c.setFillColor(LIGHT);c.setStrokeColor(LINE);c.roundRect(x,y,bw,self.bh,5,fill=1,stroke=1)
            text=p(txt,'node');tw,th=text.wrap(bw-20,self.bh);text.drawOn(c,x+10,y+(self.bh-th)/2)
            if i<len(self.nodes)-1:
                c.setStrokeColor(BLUE);c.setLineWidth(1);c.line(W/2,y-1,W/2,y-13);c.line(W/2,y-13,W/2-3,y-9);c.line(W/2,y-13,W/2+3,y-9)
            y-=self.bh+16
        c.setLineWidth(.5)
def proc(nodes,height=41):story.extend([Process(nodes,height),Spacer(1,9)])

page('Data-driven design of a helical vertical-axis wind turbine','RESEARCH PROCEDURE AND TECHNICAL REFERENCE | 01 NOVEMBER 2026')
add('This report defines the proposed computational design study, from the present CAD assembly to a ranked set of candidate rotors. It consolidates the fixed working envelope, mathematical geometry, aerodynamic evaluators, data plan, sensitivity analysis, Bayesian optimization and final CFD comparisons. It contains technical study material rather than speaking instructions.')
h('Research question')
add('Within the same rotor height and outer working radius, can changes to blade geometry and blade count increase scenario shaft energy while reducing torque fluctuations, without violating geometry or structural requirements?')
table(['Decision','Current plan'],[
('Working envelope','Height H₀ and outer radius R₀ fixed; reference area A<sub>ref</sub> = 2R₀H₀.'),
('Design inputs','Five continuous inputs: solidity, total wrap, pitch offset, chord taper and wrap distribution. One discrete input: blade count.'),
('Evaluation','DMS and mean-induction AC for broad screening; LLFVW for selected unsteady labels; CFD for ten final operating cases.'),
('Search budget','480 initial development candidates + 180 Bayesian additions + 60 sealed test candidates = 720 candidates.'),
('Objectives','Maximize a three-wind, three-hour shaft-energy scenario; minimize mean absolute torque RMS across six unsteady cases.'),
('Final comparison','Original baseline plus four finalists; each at 4 and 8 m/s, tip-speed ratio 2: ten CFD cases.')],[1,3])
h('Status of the work')
add('The CAD assembly has a recorded preparation and kinematic check. The geometry parameterization, evaluator adapters, optimization campaign and CFD results described here are <b>planned work</b>. No measured performance gain, validated optimum or completed aerodynamic dataset is claimed.')
small('Project decisions, pilot proposals and unmeasured inputs are distinguished throughout. Earlier seven-variable or larger-CFD plans are superseded.')

page('Report map and scope')
table(['Pages','Technical subject'],[
('3-4','Problem physics; why data-driven design is needed; fixed envelope and feasibility.'),
('5-8','Parameters and bounds; CAD extraction; mathematical blade definition; geometry validation.'),
('9-12','Aerodynamic quantities; DMS, AC and LLFVW; integration; evaluator calibration.'),
('13-16','Objectives and operating cases; data quantities; Morris screening; data structure.'),
('17-19','Gaussian processes; Bayesian acquisition; loop, stopping and finalist selection.'),
('20-21','Ten CFD cases; output interpretation; compute and data-quality trade-offs.'),
('22-24','End-to-end candidate flow; arithmetic example; implementation and open inputs.'),
('25-27','Notation and technical distinctions; references; coverage audit.')],[.65,3.7])
h('What the study evaluates')
add('The primary system is the rotating aerodynamic assembly: blades, attached arms, hubs and shaft. The stand is stationary. Prescribed angular speed provides a controlled comparison between designs. Fixed airfoil and construction choices keep the initial campaign focused on rotor geometry rather than simultaneously searching materials, generators and controllers.')
h('Three different mathematical models')
add('<b>Geometry model:</b> equations that recreate and modify CAD shape. <b>Performance model:</b> aerodynamic calculations that map geometry and operating conditions to loads and power. <b>Statistical surrogate:</b> a fitted approximation to evaluated performance, used to choose the next designs. Each has a different error source and needs a different validation check.')
h('Boundary of the claims')
add('This is a simulation-based research proposal. It excludes physical fabrication and testing in the present scope. Published experimental benchmarks can support evaluator validation, but the project will not produce experimental turbine measurements. Prescribed-speed results do not establish self-starting, generator efficiency, annual electrical energy, fatigue life or bearing adequacy.')
box('<b>Counting convention:</b> 720 means planned unique retained candidate geometries. Operating points, solver runs and Bayesian batches are different counts. The original CAD baseline is an additional reference unless it exactly coincides with a retained candidate; baseline checks and reruns require extra budget.')

page('1. Problem physics and the need for data')
h('How a VAWT produces torque')
add('A vertical-axis wind turbine has blades rotating around a vertical shaft. Each blade encounters a changing relative flow direction during a revolution. Lift and drag therefore change with azimuth, and only their tangential contribution generates useful shaft torque. The rotor also changes the incident wind through its wake; a downstream blade can encounter flow already disturbed by an upstream passage.')
add('A helical blade occupies different azimuths at different heights. This spreads blade loading in phase along the span and can change the total torque waveform. The effect depends on section shape, pitch, local Reynolds number, operating speed and wake interaction. A smoother appearance or a larger geometric twist does not by itself prove better power or lower total torque RMS.')
h('Why geometric intuition is insufficient')
add('Solidity changes loading and wake strength. Pitch changes angle of attack. Taper redistributes chord and loads. Helical wrap changes spanwise phase. Blade count changes passage frequency and, at fixed solidity, changes each blade chord. These relationships are coupled: a favorable change at one wind speed or tip-speed ratio may be unfavorable at another.')
add('An exhaustive search becomes expensive quickly. Five continuous inputs sampled at five levels each, with three blade-count choices, produce 5⁵ × 3 = <b>9,375 geometries</b>. At 24 steady operating points, that is 225,000 cases per evaluator before repeats or CFD. This is only a coarse grid, not a guarantee of resolving interactions.')
h('What data-driven design contributes')
add('Designed sampling creates reproducible geometry-performance pairs. Sensitivity analysis identifies influential inputs within the chosen bounds. Statistical surrogates interpolate evaluated behavior and estimate uncertainty. Bayesian optimization directs subsequent evaluations toward useful trade-offs or uncertain promising regions. It gains efficiency by choosing where to spend simulations; credibility still depends on geometry and solver quality.')
table(['Design motivation','Evidence needed'],[
('Improve energy in the same space','Matched-condition shaft power and a fixed reference area.'),
('Reduce fluctuating loading','Time-resolved total rotor torque after transients.'),
('Avoid misleading cheap-model optima','Independent evaluator checks, held-out tests and final CFD comparisons.'),
('Keep the research reproducible','Versioned inputs, conditions, raw outputs and quality flags.')],[1.25,2.5])

page('2. Fixed envelope, material and feasibility')
h('A fair comparison inside the same working cylinder')
eq('H = H₀; R<sub>outer</sub> = R₀; D₀ = 2R₀')
eq('A<sub>ref</sub> = 2R₀H₀; V<sub>ref</sub> = πR₀²H₀')
add('H₀ is the measured active rotor height and R₀ is the measured maximum radial extent of the rotating working geometry under a documented convention. They are constants, not optimizer inputs. Use the same convention in CAD, low-order analysis and CFD. The earlier approximate overall height must not be substituted for active blade span without measurement.')
add('The complete regenerated geometry, including chord projection and attachments, must satisfy the cylinder constraint. Keeping a blade reference line at a fixed radius is insufficient if larger chord or pitch moves its surface outside the cylinder. A dependent radial adjustment can enforce the full outer radius.')
h('What stays constant, and why')
table(['Fixed or controlled choice','Purpose'],[
('H₀, R₀ and reference area','Prevents performance gains caused simply by using a larger rotor.'),
('Airfoil family and surface condition','Prevents geometry search from also becoming an unbounded polar search.'),
('One material and construction specification','Keeps strength, density and construction comparisons consistent.'),
('Wind cases and speed policy','Makes differences attributable to geometry under matched operation.'),
('Evaluator settings and averaging rules','Prevents solver settings from masquerading as design improvements.')],[1.25,2.5])
h('Mass is an output, not an arbitrary objective cap')
add('Do not impose a mass ceiling merely because a lighter model is attractive. Record material volume, mass and polar moment of inertia under the fixed construction specification. Enforce physical requirements such as stress, deflection, minimum section thickness and speed limits once allowable values are established. If mass later becomes a genuine application requirement, add it transparently as a constraint or a third objective.')
small('Open inputs: exact material grade, density, shell thickness/layup, attachment details, allowable stresses, deflections and speed. A solid CAD volume does not establish the mass of a hollow or composite blade. No structural pass can be issued before these choices are defined.')

page('3. Design inputs, ranges and dependencies')
add('The design vector has <b>five continuous coordinates plus one discrete coordinate</b>. Fitted baseline shape coefficients and operating conditions are not additional independent search inputs.')
eq('x = (σ, Φ, β, τ, a, N), with N ∈ {2, 3, 4}')
table(['Input','Pilot range','Reason for including it'],[
('Solidity σ','0.80σ₀ to 1.20σ₀','Changes average loading and chord; explores a local loading variation.'),
('Total wrap Φ','0.75Φ₀ to 1.25Φ₀','Changes spanwise phase; retains baseline handedness.'),
('Pitch reference β','β₀ - 5° to β₀ + 5°','Changes incidence; bounded offset around measured baseline.'),
('Chord taper τ','-0.20 to +0.20','Redistributes chord without changing its prescribed mean.'),
('Wrap distribution a','-0.30 to +0.30','Changes where wrap occurs while preserving endpoint wrap.'),
('Blade count N','2, 3 or 4','Tests discrete blade-passage arrangements; never fractional.')],[.95,1.1,2.15])
h('Why these bounds are provisional')
add('Multiplicative limits keep candidates near the known geometry while allowing measurable changes. The taper multiplier remains positive over these bounds. The wrap-distribution bound permits modest redistribution; a derivative check rejects unwanted local reversal. The pitch range is a pilot choice, not a universal stall limit. Check bounds for geometry feasibility, polar coverage and evaluator validity before the main campaign.')
h('Key dependent relationship')
eq('σ = N c̄ / D₀  ⇒  c̄ = σD₀ / N')
add('Here c̄ is chord averaged over height. At fixed σ and D₀, increasing N reduces each blade chord. Thus N changes Reynolds number as well as passage count. Chord is derived from σ and N; adding mean chord as another free input would duplicate the same degree of freedom.')
small('Extract σ₀, Φ₀ and β₀ using these conventions. Zero baseline wrap would require an absolute range rather than a degenerate multiplicative interval. This proposal assumes the helical baseline has nonzero wrap.')

page('4. Extracting a mathematical baseline from CAD')
h('Start with measured geometry and part roles')
add('Keep the verified original assembly as the reference. Establish the shaft axis, active span origin, height, full outer radius, blade count, azimuth datum and rotation direction. Measure blades separately from arms and hubs while preserving attachment coordinates. Shaft, hubs, arms and blades rotate together; the base remains stationary.')
proc(['<b>Original CAD and coordinate system</b><br/>Shaft axis, active span, part identities and rotation sign','<b>Local blade-section extraction</b><br/>Airfoil coordinates, chord, pitch axis and section frame','<b>Baseline field fitting</b><br/>Radius, chord, azimuth and pitch/orientation versus span','<b>Reconstruction and comparison</b><br/>Recreate baseline first; then accept controlled shape changes'],height=41)
h('Extract sections in their local frames')
add('For a nonlinear blade, a horizontal slice can be an oblique cut through an airfoil and appear distorted. Use sections normal to the intended local span or original loft-section frames. Record full three-dimensional orientation, including tilt, rather than assuming every section is horizontal. Obtain normalized airfoil coordinates, chord, pitch-axis position and reference-point coordinates.')
h('Fit curves, then verify the reconstruction')
eq('f₀(s) = Σ bᵢ Bᵢ,₃(s),  s ∈ [0,1]')
add('Use cubic least-squares B-splines for baseline fields such as r₀(s), c₀(s), θ₀(s) and β₀(s), with additional orientation data if needed. Select knots by reconstruction error and smoothness. Coefficients bᵢ encode the baseline and remain fixed, rather than becoming dozens of optimizer inputs. SciPy provides least-squares spline fitting. [1]')
small('The current straight-blade Castelli reference generator in the workspace is a separate reference design. It is not an implemented parameterization of this nonlinear helical assembly.')

page('5. Mathematical parameterization')
h('Normalized baseline functions')
add('Let s be normalized active height, g<sub>c</sub>(s) the positive measured chord profile, and f₀(s) the normalized baseline wrap with f₀(0)=0 and f₀(1)=1. The measured radial field is r₀(s). Φ is nonnegative wrap magnitude; handedness h is fixed at +1 or -1.')
h('Chord redistribution with constant mean chord')
eq('M(τ) = ∫₀¹ g<sub>c</sub>(u)[1 + τ(2u - 1)] du')
eq('c(s) = (σD₀/N) g<sub>c</sub>(s)[1 + τ(2s - 1)] / M(τ)')
add('This gives ∫₀¹c(s)ds = σD₀/N for every valid τ. Taper changes chord distribution without accidentally changing solidity. With s increasing upward, positive τ biases chord toward the upper end relative to baseline. Check M(τ)>0 and a construction-dependent minimum local chord.')
h('Helical position of blade k')
eq('θ<sub>k</sub>(s) = θ<sub>start</sub> + 2πk/N + hΦ[f₀(s) + a s(1 - s)]')
eq('p<sub>k</sub>(s) = (r(s)cosθ<sub>k</sub>, r(s)sinθ<sub>k</sub>, z<sub>b</sub>+L<sub>ref</sub>s),  k=0,...,N-1')
add('The a term vanishes at both endpoints, preserving total wrap. For a monotonic baseline require f₀′(s)+a(1-2s) to retain the permitted sign. r(s) is derived by envelope enforcement, not independently optimized.')
h('Pitch relative to the measured baseline')
eq('β(s) = β₀(s) + Δβ;  Δβ = β - β₀(s<sub>ref</sub>)')
add('β is pitch at the fixed reference station s<sub>ref</sub>. A uniform offset preserves baseline pitch variation. Record the reference station, zero incidence and positive pitch direction. Calculate internally in radians.')
box('<b>Baseline recovery:</b> set σ=σ₀, Φ=Φ₀, β=β₀(s<sub>ref</sub>), τ=0, a=0 and N=N₀. Resulting surfaces and attachments must reproduce the reference CAD within declared tolerances before collecting optimization data.')

page('6. Full surfaces and geometry validation')
h('From a reference curve to an airfoil surface')
eq('X<sub>k</sub>(s,ξ) = p<sub>k</sub>(s) + c(s)[(u(ξ)-u<sub>p</sub>)e<sub>c</sub>(s) + v(ξ)e<sub>t</sub>(s)]')
add('u and v are normalized airfoil coordinates; u<sub>p</sub> identifies the pitch axis. e<sub>c</sub> and e<sub>t</sub> are local chord and thickness directions after pitch offset. Use measured section frames, rotated consistently with changed blade position. A generic curve-normal frame can twist unexpectedly and need not reproduce the CAD loft.')
h('Enforce the actual outer radius')
eq('R<sub>geom</sub>(x,κ) = max<sub>all rotating surfaces</sub> √(X² + Y²)')
add('A proposed implementation sets r(s)=κr₀(s) and solves R<sub>geom</sub>(x,κ)=R₀ within a declared geometric tolerance. κ is a dependent closure value, not a sixth continuous search input. Rebuild arm lengths and attachments consistently. Use a bounded scalar search after checking a feasible solution exists; otherwise reject. Verify complete surfaces and supports, not only reference points.')
h('Acceptance checks and their programs')
table(['Check','Implementation and acceptance evidence'],[
('Baseline reconstruction','Python/SciPy fit plus CAD comparison: profiles, chord, pitch, wrap, height, radius and surface-distance errors.'),
('Topology and intersections','CAD kernel/SolidWorks: closed solids, positive sections, no self-intersection or unintended overlaps.'),
('Joined rotating parts','Union/repair intended contacts; verify blade-to-arm continuity and export identities.'),
('Envelope and motion','Full-surface bounds and angle-resolved rotor/base checks. Coincident shaft/bore surfaces are not a bearing fit.'),
('Structural eligibility','Construction-dependent stress, deflection and speed against specified allowables. Unresolved checks stay flagged.')],[1.1,2.8])
eq('Maximize f(x) = (E<sub>3h</sub>, -J<sub>Q</sub>), with x in the allowed mixed domain and all geometry/mechanical constraints satisfied.')
small('Set tolerances from CAD accuracy and solver sensitivity during the pilot, then freeze and store them. No arbitrary tolerance is claimed as verified. A geometry pass establishes a usable shape, not aerodynamic superiority or mechanical certification.')

page('7. Aerodynamic inputs and quantities')
h('Relative velocity, incidence and Reynolds number')
eq('W = U<sub>∞</sub> + u<sub>ind</sub> - Ω e<sub>z</sub> × p')
eq('Re = ρ|W|c/μ;  q = ½ρ|W|²')
add('Project W into the section frame to compute angle of attack α with a documented sign convention. Nominal study air properties are ρ=1.225 kg/m³ and μ=1.81×10⁻⁵ Pa·s. These are controlled study values, not measured site conditions. Local Re changes with chord, radius, wind, azimuth and induced flow; it cannot be one universal value for all candidates.')
h('Airfoil data and sectional force')
eq('dL = q c C<sub>l</sub>(α,Re) dl;  dD = q c C<sub>d</sub>(α,Re) dl')
eq('dQ = (p × dF) · e<sub>z</sub>;  Q(t) = Σ<sub>blades</sub> ∫ dQ')
add('dl is physical span increment. With a tilted or curved blade, dl is not automatically dz. Preserve the evaluator’s applicable projections and inclination conventions. Transform lift and drag into global forces before taking shaft torque. Integrate contributions consistently, including support drag when the model includes it.')
h('Polar requirements')
add('Use a controlled airfoil-polar dataset covering α and Re actually visited, including treatment outside measured angles. Document roughness, transition assumptions, extrapolation and any dynamic-stall model. A static polar is not a dynamic-stall model. Low-Re separation, three-dimensional flow and blade/support interaction can remain major errors even when a solver converges.')
h('Operating speed and dimensional consistency')
eq('λ = ΩR₀/U;  Ω = λU/R₀;  rpm = 60Ω/(2π)')
add('R₀ is fixed for every design. At the same U and λ, candidates have the same commanded Ω. Do not rescale one nondimensional performance curve to all wind speeds without updating Reynolds-dependent inputs. QBlade distinguishes normalized rotor analysis from wind/rpm-dependent analyses; dimensional energy requires a consistent operating case. [2]')

page('8. Model evaluation: DMS and mean AC')
add('These inexpensive aerodynamic models are not CFD. Their project jobs are broad mean-performance screening, disagreement detection and development-data generation. Predictions remain conditional on shared geometry, polar and correction assumptions.')
h('Double Multiple Streamtube (DMS)')
add('DMS couples blade-element loads to momentum balances in streamtubes crossing the upwind and downwind rotor. A typical solve assumes induction, calculates relative flow and section loads at span/azimuth stations, updates the momentum balance, iterates and integrates torque. Downwind conditions account for prior upwind extraction. Outputs include mean torque, power and coefficient curves. [3]')
add('Run the 24 steady cases per candidate. Flag convergence failures, correction dependence and missing polar coverage. An azimuthal quasi-steady load curve may be available; it is not the project’s authoritative ripple label because the evolving three-dimensional wake is not explicitly resolved.')
h('Mean-induction Actuator Cylinder (AC)')
add('The chosen implementation is QBlade’s mean-induction AC formulation. It represents the rotor as a permeable cylindrical loading surface, integrates blade-element thrust and maps global thrust to one spatially constant mean induction factor. This updates relative inflow and integrated performance. It does not resolve arbitrary spatial induction variations as a more general actuator-cylinder solver might. [4]')
add('Run the same 24 cases with the same polars. AC supplies a second mean prediction and disagreement indicator. Record implementation and corrections; “AC” alone is insufficient specification. A numerically stable result can still have systematic physical bias.')
table(['Comparison','DMS','Mean AC'],[
('Induction','Separate streamtube/upwind-downwind balances','Uniform mean from global loading'),
('Output used','Mean torque, power and C<sub>p,ref</sub>','Mean torque, power and C<sub>p,ref</sub>'),
('Diagnostic','Convergence and correction sensitivity','Uniform-induction assumption sensitivity'),
('Shared limitations','Polar and model-form error','Polar and model-form error')],[1.05,1.45,1.45])

page('9. Unsteady evaluation and numerical integration')
h('Lifting-Line Free-Vortex Wake (LLFVW)')
add('LLFVW computes section loads from airfoil data while explicitly representing bound and wake vorticity. A time step iterates bound circulation to match loading, advances the rotor, convects existing wake with local velocity and releases shed/trailing vorticity. Induced velocities come from vortex contributions. The time history contains wake and blade-phase effects absent from a steady mean-induction calculation. [5]')
add('Its role is to supply post-transient Q(t), mean power and torque RMS for 312 selected geometries. Sum all blade and span contributions at each instant <b>before</b> calculating RMS. Summing sectional RMS values discards phase cancellation that the helical design is intended to affect.')
h('Checks before accepting an unsteady label')
add('Require bounded circulation iterations, correct rotation/torque signs, stable statistics across successive windows and sufficient azimuthal/time resolution. Record startup duration, retained revolutions, sampling and wake settings. Repeatability does not remove polar, dynamic-stall or wake-model error. Test the actual nonlinear geometry and automation interface in a pilot before promising throughput.')
h('What RK4 can and cannot do')
add('Runge-Kutta fourth order (RK4) advances a known differential equation in time. It does not infer a blade equation from a mesh; curve fitting does that. If separate rotor dynamics is later added, a possible equation is I<sub>z</sub>dΩ/dt = Q<sub>aero</sub> - Q<sub>generator</sub> - Q<sub>loss</sub>. It needs inertia and load/loss laws, not arbitrary damping.')
eq('k₁ = F(t,y); k₂ = F(t+Δt/2, y+Δt k₁/2)')
eq('k₃ = F(t+Δt/2, y+Δt k₂/2); k₄ = F(t+Δt, y+Δt k₃)')
eq('y<sub>n+1</sub> = y<sub>n</sub> + Δt(k₁+2k₂+2k₃+k₄)/6')
small('RK4 distinguishes integration from parameterization here. It is not required for the prescribed-speed campaign and is not asserted to be QBlade’s integrator. QBlade documents its own wake integration options. [5]')

page('10. Calibration, weighted models and uncertainty')
h('Use multiple evaluators without inventing confidence')
add('DMS and mean AC estimate the same mean quantities. Paired LLFVW development cases provide a more resolved model-to-model comparison. Compatible published experiments provide external checks. First quantify bias by wind, TSR and geometry region. Correct systematic bias only with a documented calibration trained on development data, retaining residual uncertainty.')
add('For comparable optimization labels, the recommended default is to freeze calibration after initial development validation. Monitor new paired cases during BO. If calibration is revised, version the change and recompute the development energy labels and historical hypervolume consistently; a change of weights must not masquerade as a better turbine.')
h('Correlation-aware weighting')
eq('ŷ = Σ wᵢ ŷᵢ;  Σ wᵢ = 1')
eq('w = Σ<sup>-1</sup>1 / (1ᵀΣ<sup>-1</sup>1)')
add('Σ is the error covariance of bias-corrected estimates on paired development validation cases. The second equation minimizes variance of an unbiased linear combination when covariance is known and invertible. It is a candidate rule, not weights already identified for this turbine. Correlated errors reduce the value of combination.')
add('With few pairs, regularize covariance and consider nonnegative weights to avoid unstable extrapolation. Test the combination against each individual model on held-out development folds. Keep raw predictions so weighting cannot hide disagreement. If combination offers no credible improvement, use one calibrated mean model and the second as a diagnostic.')
h('Why this is not automatically a Kalman filter')
add('A Kalman filter estimates a changing state through state-transition and observation equations. Static averaging of turbine evaluators does not supply those equations. The useful idea here is uncertainty-aware combination, not a claimed Kalman implementation. Agreement is weak evidence when both cheap models share polar or support-drag errors.')
h('Keep objective labels physically consistent')
add('Only mean power or energy is eligible for the steady-model combination. Unsteady RMS remains an LLFVW target. Carry calibration uncertainty into the energy surrogate as noise/discrepancy information where supported. GP uncertainty is conditional on its assumptions, not the complete physical uncertainty of a real turbine.')
box('Fit calibration and weights on development data only. The 60 sealed designs and ten CFD cases cannot tune a model and simultaneously be untouched validation of it.')

page('11. Operating cases and objective equations')
table(['Purpose','Wind U (m/s)','TSR λ','Cases/design'],[
('DMS + AC screening','4, 6, 8','0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4','24/model'),
('Selected LLFVW','4, 6, 8','1.5 and 2','6'),
('Energy scenario','4, 6, 8','2','3, from cases above'),
('Final CFD','4 and 8','2','2/reference or finalist')],[1.2,.85,1.55,1.05])
h('Mean power and fixed-reference power coefficient')
eq('Q̄ = (1/T)∫ Q(t)dt;  P̄ = ΩQ̄ at constant Ω')
eq('C<sub>p,ref</sub> = P̄ / (½ρ A<sub>ref</sub>U³);  A<sub>ref</sub> = 2R₀H₀')
add('Average over a stable post-transient window T. If Ω varies, use mean Ω(t)Q(t), not the product of separate means. C<sub>p,ref</sub> uses the common cylinder area; nonlinear radial profiles need not have identical local projected sweep.')
h('Objective 1: maximize scenario shaft energy')
eq('E<sub>3h</sub> = Σ<sub>U=4,6,8</sub> P̄(U,λ=2) × 1 hour')
add('With power in watts the result is Wh. Equal one-hour weights give a transparent comparison, not annual production or delivered electricity. No site wind distribution, generator efficiency or bearing loss is included.')
h('Objective 2: minimize absolute rotor torque fluctuation')
eq('Q<sub>RMS,j</sub> = √[(1/T<sub>j</sub>)∫(Q<sub>j</sub>(t)-Q̄<sub>j</sub>)²dt]')
eq('J<sub>Q</sub> = (1/6) Σ<sub>j=1..6</sub> Q<sub>RMS,j</sub>')
add('Compute each case about its own mean, then average the six values in N·m. Do not concatenate different-mean cases before RMS. Record Q<sub>RMS</sub>/abs(Q̄) as a diagnostic; it is unstable near zero mean. BO maximizes (E<sub>3h</sub>, -J<sub>Q</sub>).')

page('12. Dataset size and allocation')
table(['Allocation','Calculation','Geometries'],[
('Initial Morris development','3 N × 14 trajectories × (5+1) points','252'),
('Initial space-filling development','76 LHS candidates per N × 3','228'),
('Initial subtotal','252 + 228','480'),
('Bayesian additions','15 batches × 12 candidates','180'),
('Sealed test set','20 independent candidates per N × 3','60'),
('Planned candidate total','480 + 180 + 60','720')],[1.45,2.1,.6])
h('Which candidates receive which labels?')
add('All 720 candidates receive both steady models at 24 cases. The initial LLFVW subset contains <b>72 candidates</b>: four complete Morris trajectories per N, each with six points. All 180 Bayesian additions and 60 sealed candidates receive six LLFVW cases. Thus 72+180+60 = <b>312 LLFVW geometries</b>.')
eq('Steady runs: 720 × 24 × 2 = 34,560')
eq('LLFVW runs: 312 × 6 = 1,872')
add('Before sealed testing, the energy surrogate can use 660 development geometries, subject to quality and calibration acceptance. The ripple surrogate starts with 72 labels and reaches 252 after Bayesian additions. The other 408 initial candidates have no authoritative unsteady ripple label. Missing ripple is not replaced by invented results.')
h('What these counts mean')
add('A candidate is a unique parameter vector and valid geometry. A run is one geometry-condition-model combination. A Bayesian iteration here is a twelve-candidate batch. Use parameter hashes and cached outputs to prevent duplicate counts. If an invalid Morris point breaks a trajectory, regenerate a complete valid trajectory instead of silently losing its structure.')
h('Is 720 enough?')
add('It is a funded starting budget, not a dimensionality theorem. Adequacy depends on prediction errors, unresolved interactions, feasible-space coverage, repeatability and Pareto progress. Expand or redesign sampling when these diagnostics justify cost. Baseline reference runs, retries and sensitivity reruns are extra.')

page('13. Morris screening and dimensionality reduction')
h('Meaning of dimensionality')
add('The search has five continuous dimensions and one categorical blade-count dimension. Surface coordinates, fitted spline coefficients and 24 operating cases do not add independent design decisions. They describe or evaluate a geometry after its design vector is chosen.')
h('Morris elementary effects')
eq('EEᵢ(u) = [f(u + Δeᵢ) - f(u)] / Δ')
eq('μᵢ* = mean(abs(EEᵢ));  σ<sub>EE,i</sub> = std(EEᵢ)')
add('Normalize continuous inputs to [0,1]. A trajectory changes one input at a time, visiting six points for five inputs. Large μ* indicates influence over the stated ranges. Large variability indicates nonlinearity and/or interaction without identifying a unique interaction partner. Analyze both objectives separately for each N category. SALib provides sampling and analysis. [6,7]')
h('Sampling strength and limitations')
add('There are 14 steady trajectories but only four initial LLFVW trajectories per N. Ripple screening is therefore preliminary. Preserve trajectory membership; check rank stability across trajectories and conditions; use development resampling for uncertainty. Inactivity over one narrow range or operating point is not universal irrelevance.')
h('When to reduce the dimension')
add('Do not choose a smaller input count in advance. Freeze an input only if effects are consistently small for both objectives, rankings stable, no important interaction or feasibility effect appears, and validation confirms little performance loss. Record the fixed value and recheck it near promising designs. N stays categorical.')
add('Morris screens; it does not optimize. PCA is not the default: mixed geometric combinations can obscure constraints and discard a low-variance but important performance direction. With five continuous inputs, retaining all is reasonable. If reduction is justified, preserve the full original schema and record frozen values rather than rewriting the initial problem.')

page('14. Data records, failures and quality')
h('Separate designs, operating cases and raw signals')
table(['Record','Required fields'],[
('Design table','design_id/hash; σ, Φ, β, τ, a, N; H₀/R₀; stage; trajectory/batch; κ; geometry status; CAD/code versions.'),
('Case table','Design/evaluator IDs; U, λ, Ω; ρ/μ; polar/settings IDs; status; stable window; mean Q/P; coefficient; RMS if available; runtime.'),
('Signal file','Time, azimuth, total torque and relevant per-blade loads; transient cut; sampling; units/checksum.'),
('Summary','E₃h; JQ when available; individual model predictions; uncertainty; mass/inertia if defined; feasibility.'),
('Failure log','Stage, error, retries, diagnostics and disposition. Never disguise failure as zero power.')],[1.05,3.35])
h('Minimum useful quality checks')
add('Reject inconsistent units, missing conditions, nonfinite outputs, incorrect signs and incomplete signals. Check power-speed consistency, stable averaging and polar coverage. Flag extrapolation. Distinguish physically low output from numerical failure. A design with unresolved structural inputs has conditional eligibility, not a structural pass.')
h('Avoid statistical leakage')
add('Split by geometry, not operating-case rows: otherwise the same blade appears in training and testing. Keep linked trajectory points together where required. Fit calibration, transforms and model choices on development data. The 60 sealed designs assess final predictions after model and shortlist protocol freeze; they do not train the models or select candidates.')
h('Quality versus quantity')
add('Steady models cover more geometry but share systematic assumptions. Unsteady runs expose waveform behavior yet still need convergence and credibility checks. CFD adds flow resolution but small samples cannot replace coverage. More runs on biased or unconverged settings may be less useful than improving polars or verifying numerical quality.')
small('This is a proposed reproducible schema, not a claim that the dataset exists. Retain failed cases, raw signals, settings manifests and derived-table versions alongside successful data.')

page('15. Bayesian surrogate models')
h('What is fitted')
add('Fit separate Gaussian-process (GP) models for energy and negative ripple, using each objective’s actual labels. A model-list construction can combine differing training sets. Normalize continuous inputs, encode N categorically and standardize outputs with development data. Missing labels remain missing.')
h('Posterior prediction equations')
eq('y = f(X) + ε;  ε has covariance Σ<sub>n</sub>')
eq('m*(x) = m(x) + k(x,X)[K + Σ<sub>n</sub>]<sup>-1</sup>[y - m(X)]')
eq('s*²(x) = k(x,x) - k(x,X)[K + Σ<sub>n</sub>]<sup>-1</sup>k(X,x)')
add('K is covariance among evaluated inputs; k(x,X) links a new candidate to them. The posterior mean predicts performance; variance expresses remaining uncertainty under the model. Solve linear systems rather than explicitly taking inverses. Noise/discrepancy should reflect repeatability and calibration; deterministic code can still be physically biased.')
h('Continuous and categorical relationships')
add('A proposed continuous covariance is a Matérn kernel with separate length scales per input. Specify it explicitly rather than assuming a library default. BoTorch’s MixedSingleTaskGP combines continuous and categorical covariance. N is not a differentiable 2.6-blade coordinate. Mixed acquisition optimization can enumerate categories while optimizing continuous inputs. [8,9]')
h('How the surrogate is checked')
add('Use grouped development cross-validation for energy/ripple error, ranking, normalized error and prediction-interval coverage. Diagnose by N and geometry region; global accuracy can hide poor frontier predictions. Compare with a simple baseline predictor. Learning curves show whether more data help.')
box('A GP prediction selects candidates; it does not replace evaluation of finalists. GP intervals do not automatically include all polar, structural, generator or CFD model-form uncertainty.')

page('16. Bayesian acquisition and the update loop')
h('Pareto ranking rather than arbitrary objective weights')
add('A dominates B when it has at least as much energy and no more ripple, with one strict improvement. Nondominated designs form the Pareto set. Hypervolume is the dominated objective-space volume relative to a fixed inferior reference. Freeze normalization so changed units cannot create artificial progress.')
h('Acquisition rule: qLogNEHVI')
eq('α<sub>NEHVI</sub>(X<sub>new</sub>) = E[HV(P ∪ F(X<sub>new</sub>)) - HV(P)]')
add('The expectation includes predicted outcomes and uncertain noisy observations. q denotes a batch. Planned BoTorch qLogNoisyExpectedHypervolumeImprovement is a numerically stabilized logarithmic formulation of noisy hypervolume improvement. It chooses batches expected to improve trade-offs, without guaranteeing a global optimum. [10,11]')
proc(['<b>Fit and check two objective GPs</b><br/>Development observations and known feasibility','<b>Optimize acquisition across N = 2, 3, 4</b><br/>Propose twelve distinct bounded vectors','<b>Generate and validate CAD</b><br/>Reject/replace invalid candidates; record failures','<b>Evaluate steady models and six LLFVW cases</b><br/>Accept objective labels with quality/uncertainty flags','<b>Append, refit and repeat</b><br/>Up to fifteen batches; monitor prediction and frontier'],height=40)
small('The optimizer optimizes acquisition internally. Evaluators determine actual objectives externally. Feasibility requires geometric checks and, where available, learned or outcome constraints; a parameter box alone is insufficient.')

page('17. Stopping, validation and finalist selection')
h('Stopping rules')
add('The limit is 15 Bayesian batches of 12 retained candidates: 180 additions. A proposed early-stop diagnostic is less than 1% normalized hypervolume improvement for three successive batches, plus acceptable development prediction error and practical expected gains smaller than relevant uncertainty. These thresholds are pilot project choices, not convergence guarantees.')
add('Use a fixed reference and comparable feasible labels. A plateau with poor validation calls for diagnosis of coverage, bias, failures or surrogate settings. If progress persists at the limit, report a budget-limited Pareto set. Expand only after reviewing benefit and cost.')
h('Four finalist roles')
table(['Finalist','Selection evidence from evaluated development candidates'],[
('Energy leader','Highest accepted scenario energy among eligible candidates.'),
('Low-ripple alternative','Lowest JQ with energy at least baseline; report if no such role is achieved.'),
('Balanced compromise','Interior Pareto trade-off using documented normalized distance or knee-point rule.'),
('Stable alternative','Distinct candidate whose attractive rank persists under plausible development-based calibration/evaluator disagreement.')],[1.1,3.2])
add('Resolve duplicate roles with the next distinct eligible candidate. Stability here concerns modeled evaluator/calibration uncertainty, not proven manufacturing or site robustness. Define scenarios and selection rules before final comparison. Unresolved physical feasibility cannot be hidden by an attractive mean prediction.')
h('Sealed testing and final CFD')
add('Freeze models, transforms and shortlist protocol before unsealing 60 independent test geometries. Report prediction error, interval coverage and category-specific results. If serious failure leads to revision, label the revision and create fresh test data for any renewed untouched claim. Ten CFD cases then compare baseline and four finalists at matched conditions.')
small('The deliverable is a shortlist validated to a stated extent, not proof that no better rotor exists. Claims must identify condition, evaluator, objective convention and uncertainty.')

page('18. CFD evaluation: ten operating cases')
eq('(1 baseline + 4 finalists) × 2 wind speeds = 10 cases')
add('Simulate U=4 and 8 m/s at λ=2 for all five geometries with fixed R₀. CFD is a final comparison outside routine BO in this budget. Outputs and interpretation are specified here; detailed meshing/solver setup belongs in separate implementation records.')
h('CFD outputs and their jobs')
table(['Output','Meaning in this comparison'],[
('Total torque Q(t)','Waveform, mean and cyclic variation of the represented rotating assembly.'),
('Mean power P̄','Matched-point aerodynamic shaft output from torque and speed.'),
('C<sub>p,ref</sub>','Power normalized by the same envelope area and wind.'),
('Torque RMS','Post-transient deviations about each case mean, consistent with LLFVW.'),
('Flow diagnostics','Wake, pressure and velocity patterns explaining loading or disagreement.'),
('Numerical uncertainty','Repeatability and resolution/time-step/window sensitivity; extra runs are required.')],[1.15,3.2])
h('Compare designs and evaluators at matched points')
eq('Power gain (%) = 100(P̄<sub>d</sub> - P̄₀)/P̄₀, if P̄₀ > 0')
add('Use absolute differences near zero or negative baseline power. Match U, λ, area and geometry across evaluators. A difference larger than numerical uncertainty is more informative than an unsupported percentage. Keep support treatment consistent or explicitly identify differences.')
h('What ten cases do not verify')
add('They do not directly check the 6 m/s energy contribution, λ=1.5 ripple, a full power curve, annual yield or self-starting. Full E₃h and JQ remain mainly lower-order-model supported. CFD agreement is a numerical cross-check, not experimental validation. Cases used for tuning are not untouched verification.')
small('Ten excludes sensitivity reruns, failed cases and setup experiments. Check installed Ansys Student license and problem limits before committing a production case size. [12]')

page('19. Compute budget and useful data quality')
h('Back-of-the-envelope calculation')
table(['Work package','Runs','Assumption','Serial cost'],[
('Two steady models','34,560','5 seconds/run','48 hours'),
('LLFVW subset','1,872','5 minutes/run','156 hours'),
('Final CFD','10','10-40 hours/case','100-400 hours'),
('Aerodynamic subtotal','Above','Unmeasured pilot values','304-604 hours')],[1.25,.75,1.45,.85])
add('These are estimates, not measured runtimes. Baseline evaluator cases need 48 steady and six LLFVW runs unless cached, adding about 0.57 serial hours under these assumptions. Its two CFD cases are already in the ten.')
h('Costs excluded from the subtotal')
eq('CAD overhead (hours) = 720 × t<sub>CAD</sub>(minutes) / 60')
add('Also budget baseline fitting, polar curation, retries, sensitivity studies, structural checks, GP fitting/acquisition, exports and analysis. Valid Morris trajectories can require extra attempts. Measure pilot stage costs and replace assumptions before scheduling production.')
h('How to choose quality versus quantity')
add('First establish stable, interpretable evaluator output. Then use broad steady coverage, targeted unsteady labels and selective CFD. If models share poor polars, more sweeps may add little credibility. If a trusted evaluator is stable but predictions remain poor, targeted samples can help.')
add('Separate sparse-sampling uncertainty, numerical error, calibration uncertainty and model-form error. State which each interval includes. Learning curves and disagreement maps justify spending better than a universal design-count claim.')
h('Parallel wall time')
add('Parallel cases reduce serial cost, but wall time is not reliably cost divided by core count. RAM, cores per solver, license restrictions, queues and failures matter. Measure actual workstation throughput and preserve time for analysis and repairs.')

page('20. End-to-end flow of one candidate')
h('Candidate processing chain')
proc(['<b>1. Receive (σ, Φ, β, τ, a, N)</b><br/>Morris/LHS sample or Bayesian acquisition','<b>2. Build mathematical blade</b><br/>Derive chord, wrap, pitch, frames and envelope closure','<b>3. Rebuild and validate CAD</b><br/>Attachments, solid geometry, bounds and contacts','<b>4. Evaluate assigned cases</b><br/>DMS + AC for all; LLFVW for allocated subset','<b>5. Form accepted labels</b><br/>Stable-window power, E₃h and JQ where available','<b>6. Store and learn</b><br/>Update development surrogates; isolate sealed records'],height=43)
h('What happens after storage?')
add('Development observations update calibration, sensitivity diagnostics where sampling permits, and GP models. Acquisition then proposes the next batch. A sealed candidate supports final prediction assessment only. A finalist receives CFD comparison and evidence-based ranking.')
h('Failure branch')
add('If generation fails, record the vector/diagnostic and replace it under sampling rules. Retry failed solvers only under a controlled protocol; otherwise retain failed or missing labels and investigate. Never assign fictitious successful values to a failed solve or infeasible geometry.')
small('BO acts before generation when proposing parameters and after evaluation when learning their actual objective values. One geometry can require dozens of solver runs.')

page('21. Worked arithmetic example')
box('<b>Assigned values only:</b> these dimensions, torque and power demonstrate arithmetic. They are not CAD measurements or project predictions.')
h('From parameters to chord and rotational speed')
add('Assume R₀=0.15 m, H₀=0.40 m, σ=0.30 and N=3. D₀=0.30 m and A<sub>ref</sub>=0.12 m². Then c̄=0.30×0.30/3 = <b>0.030 m</b>. At the same solidity with N=4, c̄=0.0225 m, changing local Re.')
eq('At U=6 m/s, λ=2: Ω=2×6/0.15=80 rad/s; rpm=763.9')
h('From torque to power and reference coefficient')
add('Assign Q̄=0.005 N·m. Then P̄=80×0.005 = <b>0.400 W</b>. Reference wind power is 0.5×1.225×0.12×6³ = <b>15.876 W</b>. Hence C<sub>p,ref</sub>=0.400/15.876 = <b>0.0252</b>, an arithmetic value, not a target.')
h('Torque fluctuation is calculated about the mean')
add('For four equally spaced toy values [0.004, 0.006, 0.004, 0.006] N·m, Q̄=0.005 and RMS of deviations=0.001 N·m. Raw-torque RMS differs. Four samples only simplify arithmetic; actual simulations need adequate stable-cycle sampling.')
h('Energy and matched gain')
add('Assign powers [0.12, 0.40, 0.90] W at the three winds. E₃h=<b>1.42 Wh</b>. If matched baseline power at 6 m/s is 0.35 W, gain=100(0.40-0.35)/0.35=<b>14.3%</b>, not an annual-energy gain.')
h('Why the optimizer still evaluates this candidate')
add('Favorable GP predictions are hypotheses. Only geometry validation and accepted evaluator runs confirm labels. Final CAD comes from an evaluated parameter vector, not an unverified performance forecast.')

page('22. Software responsibilities and open inputs')
h('Programs and responsibilities')
table(['Program','Responsibility and present limit'],[
('Python, NumPy/SciPy','Fit geometry, generate parameters, enforce envelope, calculate metrics and orchestrate. Helical generator still to implement.'),
('SolidWorks API / CAD kernel','Rebuild blades/supports; inspect solids/contacts/bounds; export. Verified assembly is reference.'),
('SALib + SciPy QMC','Morris sampling/analysis and Latin-hypercube coverage; preserve trajectory/category IDs.'),
('QBlade/evaluator adapters','DMS, specified mean AC and LLFVW. Pilot must confirm geometry support, version, polars and batch access.'),
('BoTorch + GPyTorch','Mixed GPs, transformations, qLogNEHVI, batching and diagnostics. Proposed stack, not a completed optimizer.'),
('Ansys + postprocessing','Ten final cases; torque/power/RMS comparison. Check license limits and case credibility.')],[1.2,3.2])
h('Inputs required before the production campaign')
add('<b>Geometry:</b> H₀/R₀, baseline inputs, section frames, airfoil/pitch axis and attachments. <b>Construction:</b> material, density, shell/solid/layup, thickness, joint assumptions and allowables. <b>Aerodynamics:</b> polar coverage, corrections, support treatment and benchmarks. <b>Numerics:</b> geometry tolerances, averaging rules, repeatability and measured costs.')
h('Present CAD observations and their limits')
add('The record has a fixed base, unlocked rotor, ten rotor solids and one base solid. Shaft and bore are both 30 mm nominal: zero nominal radial clearance. Three rotor-internal overlaps, about 3.3 mm³ each, appear near lower arm/blade connections. They were retained as intended rigid contacts, not certified joints. [13]')
small('Interactive rotation showed no collision stop but was not an angle-resolved full-turn certificate. Repair/union intended contacts for fluid boundaries. Motion checks do not validate fits, structure, startup or aerodynamics.')

page('23. Notation and technical distinctions')
h('Symbols and units')
table(['Symbol','Meaning / unit'],[
('H₀, R₀, D₀','Fixed active height, full outer radius, diameter / m.'),
('σ, c̄, c(s)','Nominal solidity; height-mean chord and local chord / dimensionless, m, m.'),
('Φ, β, τ, a, N','Wrap, pitch, taper, wrap redistribution and integer blade count.'),
('s, κ','Normalized span station and dependent radial closure scale.'),
('U, Ω, λ','Wind / m/s; speed / rad/s; tip-speed ratio.'),
('ρ, μ, Re, α','Density / kg/m³; viscosity / Pa·s; Reynolds number; incidence.'),
('Q(t), Q̄, Q<sub>RMS</sub>','Instantaneous torque, mean and RMS of deviations / N·m.'),
('P̄, C<sub>p,ref</sub>','Mean shaft power / W; fixed-area power coefficient.'),
('E<sub>3h</sub>, J<sub>Q</sub>','Scenario energy / Wh; average of six absolute RMS values / N·m.'),
('μ*, σ<sub>EE</sub>','Morris mean absolute effect and effect standard deviation.'),
('GP, BO, HV','Gaussian process; Bayesian optimization; hypervolume.'),
('Σ, Σ<sub>n</sub>','Evaluator-error covariance; GP noise covariance, separated by context.')],[1.1,3.1])
h('Model validation has several meanings')
add('<b>Geometry verification</b> checks intended shape reconstruction. <b>Numerical verification</b> checks convergence and stable computation. <b>Surrogate testing</b> compares predictions with held-out evaluator outputs. <b>Physical validation</b> compares simulation with suitable experimental evidence. Agreement at one level does not certify the others.')
h('Terms that must remain precise')
add('A design is not a solver run. Morris is not an optimizer. A GP is not the CAD model. LLFVW is not CFD. Weighted averaging is not automatically Kalman filtering. Ten CFD cases are not ten new geometries. A model-based best candidate is not a proven global optimum.')

page('24. References and project evidence')
small('Primary documentation and research checked on 01 November 2026. Citations support methods. Counts, bounds, scenarios and stopping thresholds are project proposals. Check behavior against installed software versions.')
refs=[
('[1] SciPy. make_lsq_spline.','https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.make_lsq_spline.html','Least-squares cubic B-spline geometry fitting.'),
('[2] QBlade. DMS/AC Analysis Overview.','https://docs.qblade.org/src/user/bem/dms.html','Steady and dimensional analysis modes.'),
('[3] QBlade. Double Multiple Streamtube Method.','https://docs.qblade.org/src/theory/aerodynamics/dms/dmst.html','Streamtube momentum/section-load coupling.'),
('[4] QBlade. Mean Induction Actuator Cylinder Method.','https://docs.qblade.org/src/theory/aerodynamics/dms/mean_ac.html','Specific uniform mean-induction formulation.'),
('[5] QBlade. Lifting Line Free Vortex Wake.','https://docs.qblade.org/src/theory/aerodynamics/lifting_line/lifting_line.html','Bound/wake vorticity and time advancement.'),
('[6] SALib. Morris sampling API.','https://salib.readthedocs.io/en/latest/api/SALib.sample.morris.html','Trajectory elementary-effect sampling.'),
('[7] SALib. Morris analysis API.','https://salib.readthedocs.io/en/latest/api/SALib.analyze.html#SALib.analyze.morris.analyze','Effect statistics and confidence estimates.'),
('[8] BoTorch. MixedSingleTaskGP model API.','https://botorch.readthedocs.io/en/stable/models.html#botorch.models.gp_regression_mixed.MixedSingleTaskGP','Mixed continuous/categorical covariance.'),
('[9] BoTorch. Optimization APIs.','https://botorch.readthedocs.io/en/stable/optim.html','Mixed/discrete acquisition optimization.'),
('[10] BoTorch. qLogNEHVI API.','https://botorch.readthedocs.io/en/stable/acquisition.html#botorch.acquisition.multi_objective.logei.qLogNoisyExpectedHypervolumeImprovement','Logarithmic noisy multiobjective acquisition.'),
('[11] Daulton, Balandat & Bakshy (2021). Parallel Bayesian Optimization of Multiple Noisy Objectives with Expected Hypervolume Improvement.','https://arxiv.org/abs/2105.08195','Research basis for noisy batch hypervolume improvement.'),
('[12] Ansys. Student software.','https://www.ansys.com/academic/students/ansys-student','Product availability and student-license limits.'),
('[14] SciPy. LatinHypercube.','https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.LatinHypercube.html','Stratified continuous-input sampling.'),
]
for title,url,desc in refs:
    small(f'<b>{escape(title)}</b><br/>{escape(desc)} <link href="{escape(url)}" color="#2E75B6"><u>Primary source</u></link>.')
h('Local project evidence')
small('[13] output/verified_assembly/VERIFICATION.md, 31 October 2026: recorded assembly preparation, geometry observations, motion checks and limits. Current fixed-envelope specification: output/presentations/VAWT_revised13_ppt169_20261101/spec_lock.md. These records do not independently validate aerodynamic performance.')

page('25. Coverage audit and readiness')
add('This audit checks whether required information is specified, not whether simulations have been run or a physical result verified.')
h('Required-topic coverage')
table(['Topic','Coverage and remaining evidence'],[
('Problem and data-driven need','Fixed-space energy/ripple problem; coupled effects; why designed data and guided search help.'),
('Encoding and parameter choice','Five continuous + N; bounds, dependencies and equations. Baseline values need measurement.'),
('Dimensionality and reduction','Morris meaning, counts, effects and evidence-based freezing.'),
('Gathering and amount','Simulation route, schema, 720 candidates and run arithmetic. Pilot timings still required.'),
('Quality versus quantity','Shared bias, uncertainty, numerical stability, sample coverage and compute trade-offs.'),
('Objectives and equations','Energy, absolute ripple, coefficient, units and arithmetic example.'),
('Model-evaluation algorithms','DMS, specified mean AC, LLFVW, polars, calibration and integration distinction.'),
('Bayesian optimization','GPs, mixed blade count, acquisition, batches, loop and stopping.'),
('CFD and ranking','Ten cases, torque/power/RMS, roles and matched-condition limits.'),
('Validation/reproducibility','CAD checks, grouped tests, provenance and unresolved inputs.')],[1.3,3])
h('Readiness assessment')
add('<b>Report coverage: 10/10 topic groups specified.</b> This is a content audit, not an engineering-performance score. Implementation remains conditional on baseline extraction, nonlinear generation, evaluator automation, suitable polars, mechanical allowables and pilot validation. A score does not replace missing evidence.')
box('<b>Expected research output:</b> reproducible parametric CAD and data; evaluators and surrogates validated to a stated extent; an evaluated Pareto set; four distinct finalist roles where feasible; ten matched CFD comparisons; and explicit uncertainty and untested conditions.')
# Technical questions are attached immediately after the relevant subsection.
QA={}
def q(key,question,answer,question2=None,answer2=None):
    QA[key]=[(question,answer)]
    if question2:QA[key].append((question2,answer2))
q('Research question','What exactly counts as an improved design?','An evaluated candidate with a better energy-ripple trade-off under the same envelope and operating conditions, while meeting declared feasibility requirements. A power gain obtained by enlarging the rotor does not answer this research question.')
q('Status of the work','Are these optimization results already available?','No. Assembly preparation is recorded; the nonlinear generator, aerodynamic dataset, optimizer and CFD campaign are proposed. Numbers such as 720 designs and ten CFD cases describe the plan, not completed work.')
q('What the study evaluates','Does the shaft rotate with the blades?','Yes. The present concept treats blades, arms, hubs and shaft as one rigid rotating assembly, with the base stationary. The generator is conceptually at the shaft base; its torque law and electrical efficiency are outside the prescribed-speed aerodynamic study.')
q('Three different mathematical models','Is the GP the equation used to draw the blade?','No. The geometry equations generate surfaces. The aerodynamic evaluator predicts forces for those surfaces. The GP learns the relationship between design inputs and evaluated objectives so that acquisition can choose useful new inputs.')
q('Boundary of the claims','Can simulation alone prove that the turbine starts and generates electricity?','Not this campaign. Prescribed rotation bypasses startup acceleration. Electrical output additionally needs generator, drivetrain and loss models. Starting would require low-speed/static torque information and coupled rotor dynamics with credible inertia and resisting torque.')
q('How a VAWT produces torque','Why might a helical blade reduce torque fluctuations?','Different span stations reach the same loading phase at different times. Their instantaneous torque contributions can partly cancel fluctuations. The magnitude of cancellation must be calculated from the total time signal; more wrap is not automatically better.')
q('Why geometric intuition is insufficient','Why not vary one parameter and keep improving it?','One-at-a-time improvements can miss interactions. For example, pitch changes favorable at one solidity may become unfavorable when loading and induced velocity change. The designed sample and surrogate examine combinations rather than assuming independent effects.')
q('What data-driven design contributes','Why use Bayesian optimization instead of a full grid or genetic algorithm?','A full grid grows rapidly. Evolutionary methods can require many evaluations. BO uses a surrogate and uncertainty to target expensive evaluations. It is a justified candidate for this small mixed search space, not a guarantee that it always outperforms every alternative.')
q('A fair comparison inside the same working cylinder','Why fix both height and radius rather than area alone?','A fixed product 2RH would still allow taller/narrower or shorter/wider machines. Fixing both dimensions preserves the same permitted spatial envelope and speed convention while the blade geometry changes inside it.')
q('What stays constant, and why','Are fixed airfoil and material choices being declared optimal?','No. They control the scope so geometry effects can be identified. Other airfoils or construction choices could be studied later as separate campaigns or added dimensions after the present pipeline is credible.')
q('Mass is an output, not an arbitrary objective cap','Could the search prefer a heavy and mechanically unsuitable rotor?','It could if mechanical feasibility were ignored. Record mass/inertia and check defined stress, deflection and speed requirements. Avoid an arbitrary mass limit, but do not interpret a good aerodynamic score as proof of acceptable construction.')
q('Why these bounds are provisional','Why choose 20% solidity and 25% wrap changes?','They are local pilot exploration widths around the measured baseline, chosen to keep the first search manageable. They are not established optimal limits. Pilot feasibility, polar coverage and sensitivity can justify revising them before the main sampling plan is frozen.')
q('Key dependent relationship','If blade count increases, does solidity automatically increase?','Only if chord stays fixed. In this encoding solidity and blade count are selected, while mean chord is derived as σD₀/N. Thus the campaign can compare blade counts at the same nominal solidity without accidentally adding blade area.')
q('Start with measured geometry and part roles','Can we optimize directly from the imported triangular surfaces?','A surface mesh can provide measurements, but it does not supply clean independent geometry controls or assembly relationships. A reproducible parametric reconstruction is needed. Native CAD sections and reference geometry are preferable when available.')
q('Extract sections in their local frames','Why did earlier horizontal cuts look unlike an airfoil?','A horizontal plane can cut a tilted section obliquely, changing its apparent profile. This is not sufficient evidence of an incorrect blade. Compare the intended section in its own frame and verify the three-dimensional orientation.')
q('Fit curves, then verify the reconstruction','How many spline coefficients are optimized?','None in the proposed search. Enough coefficients are fitted to reconstruct the baseline, then held fixed. The five continuous controls modify interpretable geometry features; exposing all spline coefficients would greatly increase dimensionality and feasibility problems.')
q('Normalized baseline functions','Is the original nonlinear geometry replaced by a perfect helix?','No. The measured normalized chord, radius, wrap and orientation profiles retain baseline nonlinearity. The controls change their scale or distribution. A perfect helix would only be appropriate if it actually fits the original design.')
q('Chord redistribution with constant mean chord','Why divide by the integral M(τ)?','Without normalization, taper could change total mean chord as well as its distribution, confounding taper with solidity. Division by M ensures the prescribed mean chord remains σD₀/N for each candidate.')
q('Helical position of blade k','How is wrap distribution different from total wrap?','Φ sets the total endpoint angular change. The a term redistributes that change between intermediate heights while vanishing at both endpoints. A derivative constraint prevents unwanted local reversal of the intended helical progression.')
q('Pitch relative to the measured baseline','Is helical wrap the same as airfoil pitch?','No. Wrap changes the azimuthal position of a section around the shaft along height. Pitch rotates the section chord relative to its local reference frame and changes aerodynamic incidence. Both affect loads, but through different geometric mechanisms.')
q('From a reference curve to an airfoil surface','Why are a reference curve and chord alone insufficient?','They do not determine airfoil thickness, pitch-axis position or local section orientation. Those quantities are required to reproduce the loft and to place the actual surfaces correctly inside the envelope.')
q('Enforce the actual outer radius','Does the dependent scale κ add another optimization variable?','No. It is solved from the fixed-envelope condition after the independent inputs are chosen. Its value is recorded for reproducibility. Candidates with no feasible closure or unacceptable attachments are rejected.')
q('Acceptance checks and their programs','Does eliminating interference prove the model is ready in every respect?','No. Geometry checks establish usable topology and contacts. Aerodynamic validity, numerical convergence and structural eligibility require separate evidence. Intended joined contacts need repair for fluid export rather than being treated as unrelated overlapping boundaries.')
q('Relative velocity, incidence and Reynolds number','Why does a small rotor need particular care with Reynolds number?','Chord and relative speed set Re, which affects lift, drag and separation. A polar from a substantially different Re can give misleading labels. Changing N at fixed solidity changes chord, so the same polar assumption must not be carried over blindly.')
q('Airfoil data and sectional force','Can lift simply be multiplied by radius to obtain torque?','Only the force component tangential to the rotation produces shaft torque. Transform local lift and drag into the global frame and calculate the moment about the shaft, including consistent inclination and span-length treatment.')
q('Polar requirements','Can we rely entirely on computational polars?','They may be necessary, but uncertainty must be stated and credible experimental airfoil/rotor benchmarks used where possible. Extrapolation, roughness and transition assumptions should be tracked. Computational convergence does not establish correct separated-flow or low-Re behavior.')
q('Operating speed and dimensional consistency','Are wind speed and RPM extra optimizer parameters?','No. They are prescribed operating conditions. RPM follows U, λ and the fixed R₀. A separate controller/speed-policy optimization would add a new design problem; the current study keeps that policy controlled.')
q('Double Multiple Streamtube (DMS)','Why is DMS not accepted as the final ripple evaluator?','Its steady or quasi-steady assumptions simplify evolving wake interactions. A computed azimuthal torque curve can be informative, but the project requires an unsteady evaluator for the authoritative rotor waveform and ripple target.')
q('Mean-induction Actuator Cylinder (AC)','Does this AC model resolve a fully varying wake?','No. The selected mean-induction implementation uses a single induction factor. Its project role is a second cheap mean estimate, not a claim to represent every spatial wake effect. [4]')
q('Lifting-Line Free-Vortex Wake (LLFVW)','Why use LLFVW only on a subset?','It provides the time signal needed for ripple at a higher assumed cost. The subset preserves initial sensitivity trajectories and then covers every Bayesian addition, concentrating expenditure on informative development designs and independent tests.')
q('Checks before accepting an unsteady label','How do we know the startup transient has ended?','Compare torque means and RMS over successive equal windows or revolutions using a predefined tolerance. Record the retained interval. If statistics keep drifting, extend or diagnose the case rather than declaring the last samples converged.')
q('What RK4 can and cannot do','Would a revolute joint with damping replace a bearing and generator model?','It can represent an ideal kinematic axis plus an assumed resisting torque. It does not determine real friction, retention or generator loading. Prescribed-speed aerodynamics does not need these details; predictive startup dynamics would need credible laws and inertia.')
q('Use multiple evaluators without inventing confidence','Is LLFVW ground truth for calibrating DMS and AC?','No. It is a more resolved model reference, still using aerodynamic assumptions and sectional data. Calibration to LLFVW is model-to-model calibration. Suitable experimental comparison is needed to assess physical validity independently.')
q('Correlation-aware weighting','Why not give each model equal importance?','Equal weights ignore different bias, uncertainty and shared errors. Estimate performance on paired development cases and validate any combination. Strong correlation can make two agreeing models little more informative than one; unstable covariance estimates require regularization.')
q('Why this is not automatically a Kalman filter','What would be required for a genuine Kalman formulation?','A defined evolving state, transition equation, observation equation and process/observation noise models. The current task combines static performance estimates, so error-aware calibration is a more precise description than Kalman filtering.')
q('Keep objective labels physically consistent','Can cheap-model torque variation fill missing LLFVW RMS labels?','Not as an equivalent measurement. A separate multi-fidelity model would need a validated relationship between the quantities. The present plan keeps missing authoritative ripple labels missing rather than implying a validated conversion.')
q('Mean power and fixed-reference power coefficient','Why optimize energy if fixed-area power coefficient is available?','The energy scenario directly combines dimensional shaft power at the chosen winds. Cp remains useful for comparison and diagnostics. With fixed area, density and a single wind, maximizing power and Cp is equivalent; aggregation across winds also needs explicit weights.')
q('Objective 1: maximize scenario shaft energy','Why use equal one-hour wind weights?','They make the proposal transparent without pretending a site distribution is known. They are a study scenario, not an estimate of wind occurrence. A measured wind distribution could later replace these weights, requiring the objective and ranking to be recalculated.')
q('Objective 2: minimize absolute rotor torque fluctuation','Could minimizing RMS select a rotor producing almost no power?','Yes, if ripple were optimized alone. Multiobjective ranking exposes this trade-off. The low-ripple finalist additionally requires energy at least the baseline so that negligible-output designs cannot win that particular role.')
q('Which candidates receive which labels?','Why do energy and ripple have different training-set sizes?','Energy can use calibrated steady evaluations on all development designs. Authoritative ripple needs unsteady time histories, available only on 72 initial and 180 Bayesian development designs. Separate surrogate datasets preserve that distinction.')
q('What these counts mean','Why is the original baseline not included automatically in the 720?','It is an explicit reference, whereas 720 is the planned candidate sampling allocation. If it is already one retained sampled vector, cache it once; otherwise it adds one distinct geometry and its own evaluator cases. Do not double count.')
q('Is 720 enough?','What evidence would justify generating more designs?','Persistent held-out errors near the Pareto frontier, unstable sensitivity rankings, poorly covered feasible regions or continued gains larger than uncertainty. If errors come from biased polars or solver failure, more geometries alone are not the remedy.')
q('Meaning of dimensionality','Why do we sometimes say five parameters and sometimes six inputs?','Five refers to the continuous geometry controls. N adds one independent discrete input, so the full mixed problem has six inputs. Fixed H₀/R₀, derived chord, κ and operating conditions do not increase that count.')
q('Morris elementary effects','What do high μ* and high effect variability imply?','High μ* indicates influential changes over the selected bounds. High variability suggests nonlinearity or interactions, so the parameter should not be dropped on the assumption of a simple linear response. Morris does not identify an optimal value. [7]')
q('Sampling strength and limitations','Why preserve complete six-point trajectories?','An elementary effect requires linked points differing in one coordinate. Removing or replacing isolated points arbitrarily can invalidate the effect calculation. Four unsteady trajectories per category give an initial diagnostic, not a final certainty about inactive inputs.')
q('When to reduce the dimension','Must the project perform dimensionality reduction?','No. The requirement is to assess whether it is justified. With five continuous variables, retaining all can be preferable to prematurely freezing an interacting parameter. Reduction is accepted only when influence and validation evidence support it.')
q('Separate designs, operating cases and raw signals','Why retain raw torque signals after calculating RMS?','They allow the averaging window, transient removal and sampling adequacy to be checked. They also preserve blade-phase information and make corrected metric definitions reproducible without rerunning the entire simulation.')
q('Minimum useful quality checks','Should a failed simulation receive a large penalty?','Record its actual failure status first. Distinguish physical infeasibility from numerical failure. Constraint-aware acquisition can use supported feasibility information, but fictitious objective labels distort the performance surrogate and should not be inserted as successful measurements.')
q('Avoid statistical leakage','Why not randomly split operating-case rows for testing?','The same geometry would appear on both sides, making prediction look easier than generalizing to an unseen design. Split by design and respect linked trajectories. Sealed geometry outputs remain outside model fitting and shortlist decisions.')
q('Quality versus quantity','Is a larger dataset always better?','More consistent, informative data can help. More samples from the same biased settings may reinforce the bias. Diagnose the error source before choosing between additional geometries, better polars, improved numerical settings or a more appropriate evaluator.')
q('What is fitted','Is Bayesian optimization a physics-based or black-box method here?','The aerodynamic evaluators contain physics. BO treats their objective map as an expensive black box and uses a statistical model to guide sampling. The overall process is physics-informed simulation with model-based black-box optimization.')
q('Posterior prediction equations','What does the GP uncertainty actually mean?','It is uncertainty conditional on the kernel, training labels and noise assumptions. It typically grows in weakly observed regions. It does not certify that aerodynamic assumptions or material properties are correct, and it can be overconfident if the model is misspecified.')
q('Continuous and categorical relationships','Why not round a continuous blade-count prediction?','Rounding after acquisition changes the candidate and can invalidate the intended score. Enumerate allowed N values or use mixed-domain optimization so the acquisition evaluates the same categorical choice that CAD will actually build.')
q('How the surrogate is checked','What matters beyond a good average prediction error?','Check performance near the candidate frontier, ranking, uncertainty coverage and errors for each N. A small global average can hide a region where the optimizer is repeatedly misled. Learning curves help distinguish insufficient data from a poor model.')
q('Pareto ranking rather than arbitrary objective weights','Will the optimizer return one uniquely best turbine?','Usually it returns several nondominated trade-offs. A single choice requires a stated preference or role, such as maximum energy or a balanced compromise. The four finalist roles keep these different preferences explicit.')
q('Acquisition rule: qLogNEHVI','Does acquisition create the final CAD model directly?','No. It proposes a batch of parameter vectors. Geometry generation builds them, validation filters them, and evaluators return observed labels. Those observations update the next acquisition. The logarithmic formulation improves numerical behavior of the acquisition calculation, not turbine physics.')
q('Stopping rules','Does a small hypervolume gain prove convergence?','No. It can reflect limited sampling, uncertainty, model bias or exhausted budget. Use it with predictive validation and practical gain-versus-uncertainty evidence. Report the result as budget-limited if a global guarantee is unavailable, as it is here.')
q('Four finalist roles','What if the same design wins several roles?','Select the next distinct eligible evaluated candidate under the documented rule. If a role has no qualifying candidate, report that honestly rather than filling it with a predicted or structurally unresolved winner. The baseline remains a separate reference.')
q('Sealed testing and final CFD','Can we tune the optimizer after seeing the sealed test results?','Yes as a new development stage, but those tests then become development evidence. A fresh independent set is needed for a new untouched validation claim. The original sealed result should remain recorded rather than being silently replaced.')
q('CFD outputs and their jobs','Why do we need time-resolved CFD instead of mean power only?','Mean power checks energy output at the matched point; the waveform supplies RMS and cyclic-loading information. A mean alone cannot establish smoother rotation or reveal whether load peaks increased while average power improved.')
q('Compare designs and evaluators at matched points','What if a reported improvement is smaller than numerical uncertainty?','Treat the performance ordering as unresolved at that accuracy. Improve numerical evidence or report overlapping uncertainty. Do not claim a meaningful gain solely because the displayed percentage is positive.')
q('What ten cases do not verify','Will ten CFD cases validate the complete objective function?','No. They check only two winds at TSR 2 for five geometries. The missing 6 m/s and TSR 1.5 points mean full scenario energy and six-case ripple are not independently reconstructed in CFD. This is the explicit cost-versus-coverage compromise.')
q('Back-of-the-envelope calculation','Are 304-604 hours the expected calendar completion time?','No. They are serial aerodynamic cost estimates under unmeasured per-run assumptions. Parallelism may reduce wall time; setup, CAD, failed runs, numerical sensitivity, structural work and optimization overhead add cost.')
q('Costs excluded from the subtotal','How do retries affect the planned 720 designs?','720 is the target retained unique candidate count. Invalid geometry attempts, repeated solver runs and repaired trajectories add workload without automatically adding retained designs. Store both attempted and accepted counts to make the true cost visible.')
q('How to choose quality versus quantity','Where should additional compute go first?','To the diagnosed bottleneck: numerical stabilization if labels drift, polar/benchmark improvement if bias dominates, or targeted designs if a trusted evaluator is under-sampled. Do not allocate extra cases solely to make the dataset look larger.')
q('Parallel wall time','Can all cases be launched simultaneously?','Only within actual RAM, CPU and license limits. Excess parallelism can slow each solve or cause failures. Pilot measurements should determine concurrency and leave resources for CAD generation, storage and postprocessing.')
q('Candidate processing chain','Where exactly does the Bayesian optimizer appear?','After initial data collection it fits performance surrogates and proposes new parameters. After those parameters pass CAD checks and are simulated, the returned labels update its dataset. It therefore guides the loop rather than replacing its evaluators.')
q('What happens after storage?','Do sealed candidates join the Pareto search?','No. They assess prediction on independent geometries after development choices are frozen. Adding them to training or using them to select finalists would change their role and invalidate the untouched-test interpretation.')
q('Failure branch','How do we handle a design that is good aerodynamically but infeasible?','Exclude it from feasible finalist selection and retain the failed requirement. It can inform constraint learning or redesign, but it is not an eligible optimum. Do not conceal a missing requirement behind an aerodynamic score.')
q('From parameters to chord and rotational speed','Are these example dimensions the dimensions of our CAD?','No. They are assigned to explain units and dependencies. The actual H₀, R₀ and baseline inputs still require documented extraction from the present CAD. Substitute those measured values before running the study.')
q('From torque to power and reference coefficient','Is 0.0252 the expected power coefficient?','No. It follows only from the assigned torque, speed, dimensions and air density in this arithmetic example. No project Cp prediction exists yet, and this number must not appear as a measured or simulated result.')
q('Torque fluctuation is calculated about the mean','Why not calculate RMS directly on torque?','Raw RMS includes both mean loading and variation. The objective isolates fluctuations by subtracting the case mean first. Otherwise a higher mean torque could appear to have worse ripple even with an unchanged fluctuation amplitude.')
q('Energy and matched gain','Does a 14.3% gain at one point imply 14.3% more annual energy?','No. It applies only to the assigned matched operating point. Annual energy requires a wind distribution, operating policy, availability and losses, none of which are inferred from this single comparison.')
q('Why the optimizer still evaluates this candidate','Can a high acquisition score be reported as performance gain?','No. Acquisition values quantify a sampling decision under a surrogate. Only accepted evaluator outputs support a performance claim. CFD and other validation then qualify how credible that claim is.')
q('Programs and responsibilities','Are all these programs already connected?','No. The table specifies the intended architecture. The pilot must demonstrate geometry generation, evaluator input/output conversion, reproducible metrics and mixed-domain acquisition on a small set before the full campaign begins.')
q('Inputs required before the production campaign','Can optimization start before material details are known?','An aerodynamic exploratory search can start with conditional geometry checks, but final physical feasibility cannot be certified. Define construction and allowables before selecting mechanically eligible finalists, and label exploratory aerodynamic results accordingly.')
q('Present CAD observations and their limits','Are the three internal overlaps necessarily wrong?','Not if they represent bodies intended to join rigidly. They still need appropriate union/repair for a clean fluid boundary and a separate joint/structural assessment. The current record does not fully certify every body pair or mechanical detail.')
q('Symbols and units','What is the most important unit mistake to avoid?','Keep geometry in metres for SI calculations, convert degrees to radians once, distinguish rad/s from RPM, and convert energy between joules and Wh correctly. Save units in data records so incorrect scale factors can be detected.')
q('Model validation has several meanings','Does passing the sealed GP test validate the real turbine?','It validates predictions against the evaluator that produced the test labels. If that evaluator is physically biased, the GP can reproduce the bias accurately. Physical validation requires suitable independent experimental evidence.')
q('Terms that must remain precise','What should we call the final best design?','An evaluated finalist or best candidate under the stated objectives, bounds, evaluators and budget. Calling it the globally optimal turbine would imply a proof and physical generality that this workflow does not provide.')
q('Local project evidence','Why cite an internal verification record?','It supports specific observations about the current assembly and preserves their limitations. It does not substitute for independent validation of aerodynamic or structural performance. Literature and project evidence answer different questions.')
q('Required-topic coverage','Does complete report coverage mean the project is complete?','No. Coverage means required definitions, procedures and assumptions are documented. Completion needs implementation, accepted data, validation evidence and final comparisons. The report explicitly separates those future steps from present CAD observations.')
q('Readiness assessment','What is the next technical milestone?','A measured baseline and a small end-to-end pilot: recover the CAD geometry, generate valid controlled variants, run all intended evaluators, verify metric consistency and measure runtime. Use that evidence to freeze bounds and production settings.')

QA['Double Multiple Streamtube (DMS)'].append(('Can a steady model miss the benefit of helical wrap?', 'Yes. If span sections are independently averaged over complete revolutions, changing their azimuthal phase alone can leave mean power unchanged. Keep wrap controls until unsteady ripple and wake evidence are checked; apparent steady-model insensitivity is not proof of irrelevance.'))

# Add questions for the tables that precede named subsections.
q('The six-input design vector','Why were height and radius removed from the search?','They define the fixed working space. The model shape changes inside that space using five continuous controls and blade count, instead of claiming improvement from enlarging the rotor.', 'Are these bounds final?','No. They are pilot bounds to verify before generating the main dataset. Freeze the accepted ranges and record their evidence; do not change them mid-campaign without versioning the study.')
q('Initial sampling and dataset allocation','What is Latin-hypercube sampling doing?','Within each blade-count category, LHS stratifies every continuous input marginal so the 76 points span its range. It improves coverage but does not exhaust all interactions. Use reproducible seeds and store the accepted design IDs. [14]', 'Why combine Morris and LHS?','Morris supplies linked one-input changes for sensitivity, while LHS adds general coverage for surrogate fitting. They serve complementary purposes; neither is the Bayesian optimization stage.')
q('Operating-case matrix','Why use three winds and two unsteady TSR values?','The chosen cases expose behavior across a small operating scenario while limiting cost. They are controlled project choices, not proof of coverage of every wind or speed. The same conditions apply to every compared candidate.')

# Enforce the full-surface height as well as radius; section origins can differ
# from the outer surface bounds when the measured sections are tilted.
for fl in story:
    if isinstance(fl,Paragraph):
        txt=fl.text
        txt=txt.replace('Let s be normalized active height,','Let s be normalized height along the blade reference origins,')
        txt=txt.replace('z<sub>b</sub>+L<sub>ref</sub>s),  k=0,...,N-1','z<sub>b</sub>+L<sub>ref</sub>s),  k=0,...,N-1')
        if txt!=fl.text:fl.__init__(txt,fl.style)

# Attach a short technical clarification at the end of the envelope subsection.
extra_geometry = p('For tilted sections, the reference-origin span L<sub>ref</sub> need not equal the full surface height H₀. Derive the axial datum z<sub>b</sub> and L<sub>ref</sub> so the complete blade occupies the same prescribed vertical interval of height H₀; retain section shape and verify attachments. These are dependent geometric closures, not search inputs. With horizontal end sections and no axial overhang, z<sub>b</sub>=0 and L<sub>ref</sub>=H₀. Reject cases with no valid closure.')
new=[]
for fl in story:
    if isinstance(fl,Paragraph) and fl.style.name=='h2' and fl.getPlainText()=='Acceptance checks and their programs':new.append(extra_geometry)
    if isinstance(fl,Paragraph) and fl.style.name=='h1' and fl.getPlainText()=='3. Design inputs, ranges and dependencies':
        new.append(fl);new.append(p('The six-input design vector','h2'));continue
    if isinstance(fl,Paragraph) and fl.style.name=='h1' and fl.getPlainText()=='12. Dataset size and allocation':
        new.append(fl);new.append(p('Initial sampling and dataset allocation','h2'));continue
    if isinstance(fl,Paragraph) and fl.style.name=='h1' and fl.getPlainText()=='11. Operating cases and objective equations':
        new.append(fl);new.append(p('Operating-case matrix','h2'));continue
    new.append(fl)
story=new

from reportlab.platypus import CondPageBreak, KeepTogether
from reportlab.platypus.tableofcontents import TableOfContents
S['qa']=ParagraphStyle('qa',fontName='Arial',fontSize=9.5,leading=13.2,textColor=INK,leftIndent=9,rightIndent=3,spaceBefore=3,spaceAfter=9)
S['qa_label']=ParagraphStyle('qa_label',fontName='Arial-Bold',fontSize=9.1,leading=12,textColor=BLUE,spaceBefore=5,spaceAfter=4,keepWithNext=True)
S['cover']=ParagraphStyle('cover',fontName='Arial-Bold',fontSize=27,leading=32,textColor=NAVY,spaceAfter=15)

# Use continuous report pagination and a generated, clickable contents page.
body=[];active=None;qa_count=0;seen=set();skip_spacer=False

def flush_questions():
    global qa_count,active
    if active:
        if active not in QA:raise ValueError('Missing questions: '+active)
        question_block=[p('Questions and answers','qa_label')]
        for question,answer in QA[active]:
            question_block.append(p('<b>Q. '+escape(question)+'</b><br/><b>A.</b> '+escape(answer),'qa'))
            qa_count+=1
        body.append(KeepTogether(question_block))
        seen.add(active)
    active=None

for fl in story:
    if isinstance(fl,PageBreak):
        flush_questions();body.extend([Spacer(1,11),CondPageBreak(145)]);continue
    if isinstance(fl,Paragraph) and fl.getPlainText()=='TECHNICAL STUDY GUIDE':continue
    if isinstance(fl,Table) and fl._cellvalues[0][0].getPlainText()=='Pages':
        skip_spacer=True;continue
    if skip_spacer and isinstance(fl,Spacer):skip_spacer=False;continue
    skip_spacer=False
    if isinstance(fl,Paragraph) and fl.style.name in ['h1','h2']:
        flush_questions()
        if fl.style.name=='h2':active=fl.getPlainText()
        elif fl.getPlainText()=='Report map and scope':fl=p('Scope and model boundaries','h1')
    if isinstance(fl,Table) and fl._cellvalues[0][0].getPlainText().startswith('Expected research output:'):continue
    body.append(fl)
flush_questions()
assert set(QA)==seen,(set(QA)-seen,seen-set(QA))

toc=TableOfContents()
toc.levelStyles=[ParagraphStyle('toc0',fontName='Arial',fontSize=9.3,leading=13.2,textColor=INK,leftIndent=0,firstLineIndent=0,spaceBefore=2,rightIndent=16)]
toc.tableStyle=TableStyle([('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0)])
front=[p('VAWT technical study guide','cover'),p('FIXED-ENVELOPE PARAMETRIC DESIGN | RESEARCH PROCEDURE | 01 NOVEMBER 2026','small'),p('A technical reference for the presentation: geometry, aerodynamic models, data, optimization and CFD. Each named subsection includes questions and answers. Methods are distinguished from results that are not yet available.'),Spacer(1,9),p('Contents','h2'),toc,PageBreak()]
locations={}
class ReportDoc(SimpleDocTemplate):
    def afterFlowable(self,fl):
        if isinstance(fl,Paragraph) and fl.style.name=='h1':
            import hashlib
            title=fl.getPlainText();key='h_'+hashlib.sha1(title.encode()).hexdigest()[:12]
            self.canv.bookmarkPage(key);self.canv.addOutlineEntry(title,key,0,False)
            self.notify('TOCEntry',(0,title,self.page,key));locations[title]=self.page

def decorate(c,doc):
    c.saveState();c.setStrokeColor(LINE);c.setLineWidth(.5);c.line(49,49,PAGE[0]-49,49)
    c.setFont('Arial',8);c.setFillColor(GRAY);c.drawString(49,34,'VAWT | Technical study guide | 01 Nov 2026');c.drawRightString(PAGE[0]-49,34,str(doc.page));c.restoreState()

doc=ReportDoc(str(OUT),pagesize=PAGE,rightMargin=49,leftMargin=49,topMargin=40,bottomMargin=64,title='VAWT Technical Study Guide - Fixed Envelope Data-driven Design',author='VAWT Design Project',subject='Parametric geometry, aerodynamic evaluation and Bayesian optimization, with subsection questions and answers')
doc.multiBuild(front+body,onFirstPage=decorate,onLaterPages=decorate)
from pypdf import PdfReader
reader=PdfReader(str(OUT));texts=[pg.extract_text() for pg in reader.pages]
(TMP/'extracted_text.txt').write_text('\n\n'.join(f'PAGE {i+1}\n{t}' for i,t in enumerate(texts)),encoding='utf-8')
result={'output':str(OUT),'pages':len(texts),'subsections_with_qa':len(seen),'questions':qa_count,'words':sum(len(t.split()) for t in texts),'page_words':[len(t.split()) for t in texts],'bytes':OUT.stat().st_size,'section_pages':locations}
(TMP/'build_receipt.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
