"""Author the user-approved sequential sampling revision, preserving source pages."""
from pathlib import Path
from html import escape
import json, re, textwrap
import xml.etree.ElementTree as E

ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'output/presentations/VAWT_locked_sampling';D=W/'authoring-svg-flat'
NS='http://www.w3.org/2000/svg';E.register_namespace('',NS)
pages=[(1,'slide_01.svg'),(2,'slide_02.svg'),(3,'slide_03.svg'),(4,'slide_04.svg'),(5,'slide_05.svg'),(5,'model_ac.svg'),(5,'model_wake.svg'),(6,'slide_06.svg'),(6,'sampling_reduction.svg'),(7,'slide_07.svg'),(8,'slide_08.svg'),(9,'slide_09.svg'),(11,'slide_11.svg'),(13,'slide_13.svg')]
(W/'page_plan.json').write_text(json.dumps({'schema':'ppt-master.roundtrip-page-plan.v1','pages':[{'source_slide':i,'svg':s} for i,s in pages]},indent=2))
(W/'approved_revision.md').write_text('User approved: lock sequential Morris -> evaluation -> sensitivity -> checked fixing of weak parameters -> space filling -> BO. Preserve measured historical inputs. Expand original slide 5 to three model implementation slides; original slides 9-12 become two slides. Add one Morris example slide, resulting in 14 slides. Preserve cover, parameter illustration and geometry equations. Speaker notes updated; no narration, animation or transitions added. Unsteady allocation corrected to 492 for full dual-objective Morris + 180 additions + 60 sealed tests. Sources: current project deck, locked user discussion, workflow report and its cited primary documentation.',encoding='utf-8')

def text(x,y,s,size=24,bold=False,color='#243746'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{"bold" if bold else "normal"}" fill="{color}">{escape(s)}</text>'
def lines(x,y,arr,size=24,gap=32,bold=False,color='#243746'):
    return ''.join(text(x,y+i*gap,s,size,bold,color) for i,s in enumerate(arr))
def rect(x,y,w,h,fill='#F1F5F8'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#D6DFE7" stroke-width="1"/>'
def card(x,y,w,h,title,body,size=23):
    return rect(x,y,w,h)+text(x+18,y+34,title,26,True,'#16324F')+lines(x+18,y+76,body,size)
def arrow(x,y,x2,y2):
    if x2>x:pts=f'{x2},{y2} {x2-9},{y2-5} {x2-9},{y2+5}'
    elif x2<x:pts=f'{x2},{y2} {x2+9},{y2-5} {x2+9},{y2+5}'
    else:pts=f'{x2},{y2} {x2-5},{y2-9} {x2+5},{y2-9}'
    return f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="#2E75B6" stroke-width="2"/><polygon points="{pts}" fill="#2E75B6"/>'
def slide(file,idx,kicker,title,content,footer,notes):
    # For copies, keep the declared source as skeleton, then clear Slide-local content.
    source=next(i for i,n in pages if n==file)
    if not (D/file).exists():(D/file).write_bytes((D/f'slide_{source:02}.svg').read_bytes())
    r=E.parse(D/file).getroot()
    for c in list(r):r.remove(c)
    r.set('font-family','Arial, sans-serif')
    markup='<rect width="1280" height="720" fill="#FFFFFF"/>'+text(56,55,kicker,18,True,'#2E75B6')+text(56,116,title,36,True,'#16324F')+content
    markup+='<line x1="56" y1="677" x2="1224" y2="677" stroke="#D6DFE7" stroke-width="1"/>'+text(56,700,footer,15,color='#5E6D79')+text(1155,700,f'{idx:02} / 14',16,color='#5E6D79')
    for k,c in enumerate(E.fromstring(f'<g xmlns="{NS}">{markup}</g>')):
        c.set('id',f'authored-{idx}-{k}')
        r.append(c)
    E.ElementTree(r).write(D/file,encoding='utf-8',xml_declaration=True)
    (W/'notes'/f'{Path(file).stem}.md').write_text(notes,encoding='utf-8')

# Updated workflow makes the two sampling stages sequential.
c=''
stages=[('1  Parametric CAD',['Generate valid geometry']),('2  Morris plan',['252 structured designs']),('3  Evaluate + analyse',['Energy and ripple sensitivity']),('4  Fix only weak inputs',['Checked CAD default values']),('5  Space filling',['228 distinct new designs']),('6  Bayesian loop',['Propose, evaluate, update'])]
for j,(title,b) in enumerate(stages):
    x=56+(j%3)*400;y=177+(j//3)*183;c+=card(x,y,368,132,title,b,22)
    if j%3<2:c+=arrow(x+373,y+65,x+394,y+65)
c+='<polyline points="1040,309 1040,336 240,336" fill="none" stroke="#2E75B6" stroke-width="2"/>'+arrow(240,336,240,353)
c+=lines(56,559,['Keep every original observation unchanged. Remove duplicate design proposals.', 'After stopping: choose four finalists; compare them with baseline in 10 CFD cases.'],24,41)
slide('slide_03.svg',3,'WORKFLOW','Screen first, then sample the retained variables',c,'Agreed sequence; parameter fixing is conditional on sensitivity and follow-up checks.', 'Morris is completed before space filling. Generate and evaluate 252 structured designs, analyse sensitivity, and fix only consistently weak inputs after checking the baseline value. Then generate 228 distinct space-filling designs over the retained variables and start the Bayesian loop. Historical input values and outputs stay unchanged.')

# Each model gets its own implementation page with inputs, operations and outputs.
c=rect(56,168,1168,72)+text(74,213,'Inputs: blade sections + polars + geometry + wind U + TSR λ',27,True,'#16324F')
c+=card(56,275,365,222,'1  Divide the rotor',['Use streamtubes and', 'blade elements; separate', 'upwind / downwind passes.'])
c+=card(457,275,365,222,'2  Solve induction',['Iterate flow reduction until', 'momentum change matches', 'blade-element forces.'])
c+=card(858,275,366,222,'3  Integrate loads',['Sum tangential loads into', 'mean torque, power and C_P.', 'Store convergence status.'])
c+=arrow(427,382,450,382)+arrow(828,382,851,382)
c+=lines(56,551,['Job: fast mean-performance screening across many designs and conditions.', 'Our adapter must verify helical geometry support and output units.', 'Mean estimates do not supply validated unsteady torque-ripple labels.'],24,38)
slide('slide_05.svg',5,'I / MODEL EVALUATION · DMS','DMS gives a fast mean-performance estimate',c,'[1] QBlade DMS theory and analysis overview; implementation and benchmarking are planned.', 'The double multiple streamtube model divides the rotor flow into upwind and downwind streamtube passages. It iterates induced flow using momentum balance and section forces, then integrates torque and power. Our implementation must supply the actual section polars, helical geometry and operating conditions, and record convergence. Its role is mean-performance screening, not validated unsteady ripple.')
c=rect(56,168,1168,72)+text(74,213,'Inputs: the same geometry, section polars and conditions used by DMS',26,True,'#16324F')
c+=card(56,275,365,222,'1  Cylindrical actuator',['Represent blade loading', 'on a permeable cylinder;', 'evaluate section forces.'])
c+=card(457,275,365,222,'2  Mean induction',['This implementation uses', 'one global mean flow-', 'reduction estimate.'])
c+=card(858,275,366,222,'3  Mean performance',['Integrate loads around', 'the rotor; return mean', 'torque, power and C_P.'])
c+=arrow(427,382,450,382)+arrow(828,382,851,382)
c+=lines(56,551,['Job: provide a second mean estimate and expose DMS / AC disagreement.', 'Keep both outputs. Calibrate only using suitable paired development cases.', 'Agreement between two models does not establish physical accuracy.'],24,38)
slide('model_ac.svg',6,'I / MODEL EVALUATION · ACTUATOR CYLINDER','AC provides a second mean-performance estimate',c,'[1] QBlade mean-induction AC implementation; retain evaluator identity in the dataset.', 'The chosen actuator-cylinder formulation represents the rotor as a permeable cylindrical actuator and applies a global mean induction estimate. It gives a second mean-performance label at the same operating conditions as DMS. Store the two estimates separately and inspect their disagreement. Calibration or weighting requires paired development evidence; agreement alone is not proof of accuracy.')
c=rect(56,168,1168,72)+text(74,213,'Inputs: geometry + polars + wind / speed + time and wake settings',26,True,'#16324F')
c+=card(56,275,365,222,'1  Resolve blades',['Represent sectional loads', 'with lifting lines and', 'polar-based forces.'])
c+=card(457,275,365,222,'2  Evolve the wake',['Advance shed vortices;', 'update induced velocities', 'and loads over time.'])
c+=card(858,275,366,222,'3  Process Q(t)',['Discard startup; use full', 'late revolutions to obtain', 'mean torque and RMS.'])
c+=arrow(427,382,450,382)+arrow(828,382,851,382)
c+=lines(56,551,['Q_RMS = √mean[(Q(t) − Q̄)²]      Lower RMS means smoother rotor torque.', 'Job: supply ripple labels for Morris screening and Bayesian optimisation.', 'Check duration and time resolution; prescribed speed does not test self-starting.'],23,38)
slide('model_wake.svg',7,'I / MODEL EVALUATION · UNSTEADY WAKE','The wake model supplies the torque history',c,'[2] QBlade lifting-line free-vortex wake theory; polar and model validation remain required.', 'The unsteady wake model represents blade loading using lifting lines and evolves the shed wake over time. It produces a rotor torque history. We discard startup and calculate mean torque and fluctuation over complete late revolutions, checking temporal convergence. These ripple labels are needed for both-objective sensitivity and optimisation; forced-speed simulation does not demonstrate self-starting.')

# Morris example uses a short three-change excerpt, not a misleading independent sweep.
c=text(56,177,'Illustrative path excerpt: all unlisted inputs are held fixed.',23,color='#5E6D79')
c+=rect(56,203,716,48)
for x,t in [(72,'Design'),(195,'R_g (mm)'),(375,'Φ (°)'),(530,'Chord scale')]:c+=text(x,235,t,23,True,'#16324F')
rows=[('A','120','100','1.00'),('B','120','120','1.00'),('C','125','120','1.00'),('D','125','120','1.10')]
for j,row in enumerate(rows):
    y=292+61*j
    for x,t in zip((72,195,375,530),row):c+=text(x,y,t,26)
    if j<3:c+=text(75,y+26,['A → B: only twist changes','B → C: only radius changes','C → D: only chord changes'][j],17,color='#2E75B6')
c+=card(812,203,412,285,'Evaluate, then compare',['Simulate every design.', 'For each pair, measure', 'the output change divided', 'by the input change.', 'Repeat at different settings.'],23)
c+=lines(56,548,['Five continuous inputs: six designs form one complete Morris path.', '14 paths × 6 designs × 3 blade counts = 252 designs.', 'Analyse energy and ripple effects; a weak effect must be consistent.'],25,42)
slide('slide_06.svg',8,'SAMPLING / MORRIS PROCEDURE','Morris changes one input at each step',c,'Illustrative input values, not evaluated results. [3] SALib Morris sampling and analysis.', 'A Morris path changes one input at each step. This shortened example changes twist, then radius, then chord, while unlisted inputs remain fixed. Each adjacent pair gives an elementary effect after simulation. Our full plan has five continuous inputs, six designs per path, fourteen paths and three blade counts, giving 252 designs. Sensitivity is calculated after evaluation, across many such comparisons.')
c=card(56,169,566,174,'1  Decide what can be fixed',['Check both energy and ripple sensitivity.', 'If thickness is consistently weak, verify', 'fixing it at the original CAD value.'],23)
c+=card(658,169,566,174,'2  Fill the remaining space',['Generate 228 distinct new combinations.', 'Vary retained inputs; supply the fixed', 'thickness from the configuration.'],23)
c+=rect(56,377,1168,49)
for x,t in [(74,'Data / proposals'),(451,'Thickness example'),(875,'Treatment')]:c+=text(x,410,t,24,True,'#16324F')
for y,row in [(463,('Morris observations','Keep tested values','Never rewrite old rows')),(508,('Space-filling designs','CAD default, if frozen','Vary other inputs')),(553,('Bayesian proposals','Same fixed default','Constrain before search'))]:
    for x,t in zip((74,451,875),row):c+=text(x,y,t,22)
c+=lines(56,604,['Check all six inputs for duplicates; reuse matching results and replace the proposal.', 'Keep full inputs in the surrogate; restrict future search to selected fixed values.'],22,35)
slide('sampling_reduction.svg',9,'SAMPLING / LOCKED DECISION','Freeze future inputs; preserve old observations',c,'If no input is reliably weak, retain all six. Fixing a parameter is not automatic.', 'Morris screening comes first. We fix an input only when both objectives and follow-up checks support it; the initial fixed choice is the CAD default. Old Morris rows keep their tested values. Space-filling and Bayesian proposals use the fixed value, while other inputs vary. Every record retains all inputs, exact duplicate design proposals are replaced, and the surrogate is conditioned on actual historical inputs rather than deleting the frozen column.')

# Optimisation pages rewritten to match the locked sampling decision.
c=card(56,174,566,190,'Gaussian-process models',['Learn energy and torque-RMS responses', 'from actual evaluated observations.', 'Predict a mean and uncertainty.'],24)
c+=card(658,174,566,190,'qLogNEHVI acquisition',['Score batches expected to improve', 'the energy–ripple Pareto trade-off.', 'Compare permitted blade counts.'],24)
c+=card(56,399,566,190,'Restricted candidate search',['Search retained variables only.', 'Insert frozen CAD defaults before', 'generation; reject invalid geometry.'],24)
c+=card(658,399,566,190,'Preserve the training evidence',['Morris values remain unchanged.', 'Keep full input vectors and constrain', 'future proposals to the fixed slice.'],24)
c+=text(56,638,'The optimiser proposes parameters. Aerodynamic evaluators provide the labels.',25,True,'#16324F')
slide('slide_07.svg',10,'II / BAYESIAN OPTIMISATION','Learn the trade-off and choose the next batch',c,'[4, 5] BoTorch GP, qLogNEHVI and mixed-variable search. GP uncertainty is not total physical error.', 'Gaussian-process models learn energy and ripple from evaluated observations, retaining the full historical parameter values. The acquisition function scores batches for expected Pareto improvement. Future search is restricted to retained variables and permitted blade counts, with frozen defaults supplied before CAD generation. The optimiser proposes designs; evaluators provide the objective labels.')
c=''
for j,(t,b) in enumerate([('1  Fit models',['Use accepted development data']),('2  Propose 12',['Search only active inputs']),('3  Generate + check',['Use fixed configuration values']),('4  Evaluate',['Mean and unsteady labels']),('5  Update records',['Keep outcomes and failures']),('6  Stop or repeat',['Check budget and progress'])]):
    x=56+(j%3)*400;y=177+(j//3)*183;c+=card(x,y,368,132,t,b,22)
    if j%3<2:c+=arrow(x+373,y+65,x+394,y+65)
c+='<polyline points="1040,309 1040,336 240,336" fill="none" stroke="#2E75B6" stroke-width="2"/>'+arrow(240,336,240,353)
c+=lines(56,558,['Maximum: 15 batches × 12 designs = 180 additions.', 'Proposed stop: three batches below 1% hypervolume gain, with acceptable validation.', 'Keep 60 test designs sealed. A plateau does not prove a global optimum.'],23,40)
slide('slide_08.svg',11,'II / BAYESIAN OPTIMISATION','Every proposed design returns to the evaluators',c,'[4] BoTorch. Counts and stopping thresholds are proposed study choices.', 'The loop fits models, proposes twelve designs, generates and checks CAD, evaluates performance, then updates data. Frozen inputs stay fixed before the search rather than being overwritten afterwards. The maximum is fifteen batches, or 180 additions. Small hypervolume gain over three batches can trigger stopping only with acceptable validation; sixty independent test designs remain sealed.')

# Original 9-12 are compressed into two pages.
c=card(56,170,566,185,'10 final CFD cases',['Baseline + 4 distinct finalists', 'Each at 4 and 8 m/s; TSR λ = 2', 'ω = λU / actual swept radius'],25)
c+=card(658,170,566,185,'Outputs from ANSYS Fluent',['Torque history Q(t), mean torque', 'Mean power and torque RMS', 'Matched gains over baseline'],25)
c+=rect(56,391,1168,206)
c+=lines(76,430,['Mean power: P̄ = ωQ̄', 'Scenario energy: E = Σ Δt_k P̄_k', 'Torque fluctuation: Q_RMS = √mean[(Q − Q̄)²]', 'Footprint coefficient: C_P,ref = P̄ / (0.5ρ A_ref U³),  A_ref = 2R_max H₀'],24,43)
c+=lines(56,632,['Search: maximise scenario energy and minimise mean ripple over six operating cases.'],23)
slide('slide_09.svg',12,'III / CFD AND PERFORMANCE','Compare energy and smoothness with the baseline',c,'Two CFD conditions are selected checks, not validation of the complete operating scenario.', 'The ten CFD cases compare five geometries at two wind speeds and a common tip-speed ratio of two. Rotational speed follows each geometry’s actual swept radius. We extract torque histories, mean power and torque RMS and compare against the baseline at matched conditions. Search objectives are scenario energy and mean ripple across six operating cases; two final CFD conditions do not validate the entire scenario.')
c=card(56,169,415,376,'Data budget',['252 Morris designs first', '228 space-filling designs next', '480 initial + up to 180 BO', '+ 60 sealed tests = 720 total', '', '492 unsteady designs*', '10 final CFD cases'],23)
c+=card(507,169,344,180,'Energy leader',['Largest supported', 'scenario energy among', 'feasible evaluated designs.'],22)
c+=card(880,169,344,180,'Low ripple',['Smallest torque RMS;', 'scenario energy must', 'meet the baseline.'],22)
c+=card(507,375,344,180,'Balanced',['Choose near the ideal', 'of high energy and low', 'ripple after normalisation.'],22)
c+=card(880,375,344,180,'Robust alternative',['Gains and feasibility', 'survive small input changes;', 'verify with aero checks.'],22)
c+=lines(56,595,['*252 Morris + 180 BO + 60 tests; required for full two-objective screening.', 'Pilot timing, benchmark and robustness checks need a separate allowance.'],22,34)
slide('slide_11.svg',13,'DATA BUDGET / FINAL SELECTION','Four finalists serve four clearly defined purposes',c,'Unsteady allocation revised from 312 to 492; model estimates remain provisional until pilot runs.', 'The initial dataset is 252 Morris designs followed by 228 space-filling designs. Up to 180 Bayesian additions and sixty sealed tests give 720 designs. Complete energy-and-ripple Morris screening requires unsteady labels for the 252 Morris designs; including all additions and tests raises the maximum unsteady allocation to 492. The energy leader maximises scenario energy. The low-ripple choice minimises torque RMS while meeting baseline energy. The balanced choice is near the ideal of high normalised energy and low normalised ripple. The robust alternative must retain gains and feasibility under declared small perturbations, checked with aerodynamic evaluations. Benchmarking and those perturbations need an additional budget allowance.')

# Preserve the original visual content of cover, parameter picture and equations.
# Renumber all selected pages to the final roster and retain source references.
for idx,(source,file) in enumerate(pages,1):
    p=D/file;s=p.read_text(encoding='utf-8')
    s=re.sub(r'\b\d{2} / 13\b',f'{idx:02} / 14',s)
    p.write_text(s,encoding='utf-8')

lock={'status':'agreed_procedure','date':'2026-11-02','parameters':['guide_radius','total_twist','twist_distribution','chord_scale','thickness_setting','blade_count'],'morris':{'continuous_dimensions':5,'blade_counts':[2,3,4],'paths_per_blade_count':14,'designs':252,'required_labels':['scenario_energy','torque_ripple']},'fixing':{'automatic':False,'require_consistently_weak_effects_on_both_objectives':True,'require_follow_up_checks':True,'candidate_fixed_value':'original CAD default','historical_inputs_and_outputs':'preserve unchanged'},'space_filling':{'new_distinct_designs':228,'stage':'after sensitivity and accepted fixing decisions','active_dimensions':'retained variables','frozen_inputs':'chosen CAD defaults','duplicates':'compare full parameter vector with declared numerical tolerance; reuse compatible evaluated cases and replace duplicate design proposals'},'bayesian':{'max_batches':15,'batch_size':12,'frozen_inputs':'restrict before acquisition search','surrogate':'retain actual full historical inputs; never erase frozen-variable values'},'test_designs':60,'max_total_designs':720,'unsteady_allocation':{'morris':252,'bayesian':180,'sealed':60,'total':492,'operating_cases_per_design':6,'extra_benchmark_and_robustness_cases':'budget separately'},'final_cfd_cases':10,'open_decisions':['numerical bounds','thickness mapping and baseline default convention','sensitivity acceptance tolerances','polar coverage','operating scenario durations','robustness perturbation sizes and performance tolerances']}
(ROOT/'designs/sampling_procedure_locked.json').write_text(json.dumps(lock,indent=2),encoding='utf-8')
(W/'sampling_procedure_locked.json').write_text(json.dumps(lock,indent=2),encoding='utf-8')
# Update existing renderer to inspect this revision independently.
s=(ROOT/'tools/render_vawt_revision.mjs').read_text()
s=re.sub(r"const root='[^']+';",f"const root='{W.as_posix()}';",s)
(ROOT/'tools/render_locked_sampling.mjs').write_text(s)
print('Prepared 14-slide revision and agreed sampling procedure.')
