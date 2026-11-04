"""Create the project-specific Bayesian optimisation learning guide."""
from pathlib import Path
from html import escape
import math,json,re
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,KeepTogether,Preformatted
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing,Rect,String,Line,Polygon,Circle
from reportlab.graphics.charts.lineplots import LinePlot
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/pdf';OUT.mkdir(exist_ok=True)
QA=ROOT/'tmp/pdfs/bayesian_guide';QA.mkdir(parents=True,exist_ok=True)
for name,f in [('Arial','arial.ttf'),('ArialBold','arialbd.ttf'),('Mono','consola.ttf')]:pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+f))
NAVY=HexColor('#16324F');BLUE=HexColor('#2E75B6');INK=HexColor('#243746');PALE=HexColor('#F1F5F8');BORDER=HexColor('#D6DFE7')
ss=getSampleStyleSheet()
ss.add(ParagraphStyle(name='BodyG',fontName='Arial',fontSize=11,leading=16,spaceAfter=11,textColor=INK))
ss.add(ParagraphStyle(name='TitleG',fontName='ArialBold',fontSize=23,leading=28,spaceAfter=15,textColor=NAVY,keepWithNext=True))
ss.add(ParagraphStyle(name='SmallG',parent=ss['BodyG'],fontSize=9.2,leading=12.7,spaceAfter=8))
ss.add(ParagraphStyle(name='EqG',fontName='Mono',fontSize=10.3,leading=15,spaceBefore=3,spaceAfter=13,textColor=NAVY,backColor=PALE,borderPadding=8))
ss.add(ParagraphStyle(name='KickG',fontName='ArialBold',fontSize=10,leading=13,spaceAfter=10,textColor=BLUE))
ss.add(ParagraphStyle(name='CellG',parent=ss['BodyG'],fontSize=9.8,leading=13,spaceAfter=0))
ss.add(ParagraphStyle(name='CodeG',fontName='Mono',fontSize=9.4,leading=14,spaceAfter=15,textColor=NAVY,backColor=PALE,borderPadding=8))
story=[];log=[]
def para(s,style='BodyG'):return Paragraph(escape(s),ss[style])
def add(s):story.append(para(s));log.append(s)
def eq(s):story.append(para(s,'EqG'));log.append(s)
def table(rows,widths):
    data=[[para(str(v),'CellG') for v in row] for row in rows]
    t=Table(data,colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.5,BORDER),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story.extend([t,Spacer(1,12)]);log.extend(' | '.join(map(str,r)) for r in rows)
def io(inn,out):
    table([['Expects as input','Returns as output'],[inn,out]],[250,250])
def page(n,title,inn=None,out=None):
    story.append(PageBreak());story.extend([para('VAWT / BAYESIAN OPTIMISATION','KickG'),para(f'{n}. {title}','TitleG')]);log.append(f'## {n}. {title}')
    if inn:io(inn,out)
def arrow(d,x,y,x2,y2):
    d.add(Line(x,y,x2,y2,strokeColor=BLUE,strokeWidth=1.3))
    if x2>x:pts=[x2,y2,x2-6,y2+3,x2-6,y2-3]
    elif x2<x:pts=[x2,y2,x2+6,y2+3,x2+6,y2-3]
    elif y2>y:pts=[x2,y2,x2-3,y2-6,x2+3,y2-6]
    else:pts=[x2,y2,x2-3,y2+6,x2+3,y2+6]
    d.add(Polygon(pts,fillColor=BLUE,strokeColor=None))
def flow(nodes,caption):
    d=Drawing(500,216)
    loc=[(0,140),(175,140),(350,140),(350,56),(175,56),(0,56)]
    for (title,sub),(x,y) in zip(nodes,loc):
        d.add(Rect(x,y,150,60,fillColor=PALE,strokeColor=BORDER))
        d.add(String(x+9,y+38,title,fontName='ArialBold',fontSize=10.2,fillColor=NAVY))
        for j,line in enumerate(sub):d.add(String(x+9,y+21-j*13,line,fontName='Arial',fontSize=9.4,fillColor=INK))
    for a,b in [((150,170),(175,170)),((325,170),(350,170)),((425,140),(425,116)),((350,86),(325,86)),((175,86),(150,86))]:arrow(d,*a,*b)
    d.add(String(0,24,caption,fontName='Arial',fontSize=9.2,fillColor=NAVY));return d

story.extend([para('LEARNING GUIDE / 3 NOVEMBER 2026','KickG'),Paragraph('Bayesian optimisation<br/>for our VAWT project',ss['TitleG'])])
add('From evaluated parameter combinations to the next batch of designs. This guide explains every working component, its expected inputs, its outputs and its connection to the next component.')
add('The proposed system uses two objective GPs, qLogNEHVI and multi-start L-BFGS-B. These are planned components; the project does not yet have a completed production optimiser or a validated optimised rotor.')
story.append(flow([('1  Observations',['Morris + space filling']),('2  Prepare data',['Check labels and scale']),('3  Fit GPs',['Energy and ripple']),('4  Score trials',['qLogNEHVI']),('5  Search inputs',['Multi-start L-BFGS-B']),('6  Evaluate choices',['CAD + aero -> update'])],'Repeat after adding evaluated results. Finalists receive separate CFD checks.'))
add('Read sections 1-8 to understand the prediction models, 9-14 to understand how new combinations are chosen, and 15-20 to understand the full cycle and implementation limits.')
add('All numerical prediction and performance examples are illustrative. Approved parameter bounds are project inputs; successful geometry generation across those bounds is not yet certified.')

page(1,'The roles of the components')
table([['Component','What it does','What it does not establish'],['Dataset','Records inputs and evaluated objectives','An unevaluated prediction is not an observation'],['Energy GP / ripple GP','Predict each output and uncertainty','Do not choose the next design by themselves'],['qLogNEHVI','Score expected trade-off improvement','Does not divide parameter ranges into sections'],['L-BFGS-B search','Adjust continuous inputs to increase that score','Does not run aero simulations at every step'],['CAD and aero pipeline','Check and evaluate selected designs','Predicted improvement can still fail'],['Update / stopping','Refit and decide whether to continue','Does not prove a global optimum']],[105,195,200])
add('One evaluated design is one six-parameter combination. One aerodynamic case is that design at a particular condition and evaluator. One Bayesian batch is a set of new designs selected before their evaluations return. An inner search iteration is only a numerical adjustment while finding that batch.')
add('Our provisional batch size is 12. The budget is up to 15 batches, or 180 additional designs. Twelve does not mean twelve subdivisions of every parameter bound. Every proposed combination may use the whole allowed domain, except parameters explicitly fixed after screening.')
add('BoTorch separates model fitting, acquisition construction and acquisition optimisation. We follow that separation so each output can be checked before it is used. [1]')

page(2,'The dataset and its two objective labels','Design records, raw aerodynamic cases, quality flags and scenario definition.','Training inputs X; separate energy and ripple observations; missing-label masks.')
add('Each accepted record stores x = [R_g, Phi, a, s_c, k_t, N]. The two responses are scenario energy E and torque fluctuation J_Q. If all labels exist for 500 designs, X has 500 rows and 6 columns; energy and ripple each have 500 scalar observations. Five hundred is an explanatory example, not our agreed initial count of 480.')
eq('E(x) = sum_k duration_k * mean_power_k(x)\nJ_Q(x) = mean_k torque_RMS_k(x)'.replace('\n',';  '))
add('The durations, operating conditions, startup removal and averaging windows are part of each label. Store their versions. A change in label definition creates a different target, even when the CAD inputs are identical.')
table([['Design','Inputs','Energy','Ripple'],['A','Complete six-value vector','Evaluated','Evaluated'],['B','Complete six-value vector','Missing wake result','Missing'],['C','Complete six-value vector','Evaluated','Evaluated']],[55,180,140,125])
add('Do not enter zero for a failed or missing result. A missing ripple label does not mean a perfectly smooth rotor. Distinguish rejected geometry, nonconverged solver and completed evaluation. The objective models may use different input rows when their labels differ, using a compatible model arrangement. [2]')
add('The 60 sealed tests stay out of preprocessing decisions, fitting, calibration and acquisition tuning. Development validation is separate. For averaged power, retain the raw DMS, AC and wake outputs as well as the combined label.')

page(3,'Bounds, active variables and frozen defaults','Approved bounds and the accepted Morris-screening decision.','A search configuration specifying active inputs, fixed inputs and allowed blade counts.')
table([['Parameter','Baseline','Allowed initial range'],['Guide radius R_g','127.5 mm','110-130 mm'],['Total twist Phi','123 degrees','90-150 degrees'],['Twist distribution a','0','-0.4 to +0.4'],['Chord scale s_c','1','0.8-1.2'],['Thickness multiplier k_t','1','0.8-1.2'],['Blade count N','3','2, 3 or 4']],[210,120,170])
add('Blade height stays at 410 mm. The fixed outer envelope is checked on the full blade; guide radius is not swept radius. Thickness uses (t/c)_new,i = k_t*(t/c)_baseline,i, so k_t = 1 preserves the differences between baseline sections.')
add('If evidence supports fixing thickness, future search imposes k_t = 1, or another accepted value. The historical Morris rows retain the values actually evaluated. Keep the thickness column when fitting a model to those rows; otherwise different historical designs would appear identical.')
eq('Future proposals: x = [R_g, Phi, a, s_c, 1, N]  (if thickness is frozen)')
add('If no parameter is consistently weak, retain all inputs. A weak effect on energy alone does not justify fixing a parameter that influences ripple. The bounds are approved exploration limits, not proof that every combination is feasible.')

page(4,'Input scaling and output standardisation','Training inputs, bounds and training-only output statistics.','Scaled arrays plus stored forward/inverse transforms.')
eq('z_i = (x_i - lower_i) / (upper_i - lower_i)')
add('Scaling makes continuous inputs numerically comparable. With twist bounds 90 to 150 degrees, 120 degrees becomes (120-90)/60 = 0.5. A new proposed z = 0.75 maps back to 90 + 0.75*60 = 135 degrees. The physical design is unchanged.')
eq('y_standard = (y - training_mean) / training_std')
add('Standardise energy and ripple separately. If energy has training mean 7 Wh and standard deviation 2 Wh, 9 Wh becomes 1. Convert a standardised prediction back using mean_physical = training_mean + training_std*mean_standard. Its standard deviation is multiplied by training_std; do not add the mean to a standard deviation.')
add('Frozen inputs need a nonzero original scaling range or a deliberate fixed-feature representation. Do not divide by an artificial zero-width range. Blade count is discrete: use a count-aware model and legal integer choices rather than accepting fractional counts.')
add('Store transforms in the model checkpoint. Training standardisation may be refitted on updated training data, but the physical objective transformation and reference point used to compare hypervolume progress must remain consistent. Never fit preprocessing statistics using the sealed tests.')

page(5,'What a GP represents','Scaled observations, prior mean, kernel and observation-noise assumptions.','A fitted probability model for an objective as a function of the complete input vector.')
add('For one varying input, the GP predicted mean can be drawn as a curve. For several inputs it is a response surface. It is not the physical blade surface. Two designs with the same twist can have different predicted energy when their radius or section geometry differs.')
eq('f_E(x) ~ GP(m_E(x), k_E(x,x\u2032));   f_Q(x) ~ GP(m_Q(x), k_Q(x,x\u2032))')
add('We propose separate energy and ripple GPs. They use the same type of design inputs but may have different fitted settings. Their kernels describe relationships between input combinations. Separate objective models do not automatically learn correlation between energy and ripple.')
add('The prior mean describes the function before conditioning on observations. The kernel describes covariance. A likelihood connects the latent objective function to observed simulation labels, including a declared numerical/noise treatment. These are the basic GP components. [3]')
add('For our rotor, the important relationship is joint: how a full combination maps to an output. Do not fit six unrelated one-dimensional curves and assume their sum reproduces all interactions. It is also incorrect to call the proposed GPs neural networks, although both can perform prediction tasks.')
add('Prediction requires a trial input vector. L-BFGS-B and its initialisation routine supply such vectors during the later acquisition search. The GP does not invent a parameter combination merely by being fitted.')

page(6,'The kernel and the relationship matrix','Two input combinations and kernel settings such as length scales.','Their covariance k; the complete training covariance matrix K.')
eq('k(z,z\u2032) = sigma_f^2 * exp[-0.5 * sum_i ((z_i-z\u2032_i)/ell_i)^2]')
add('This RBF expression is an explanatory kernel, not a final validated choice. Nearby inputs have stronger covariance under this rule. Each ell_i is a length scale. A shorter length scale permits faster changes along that input; a longer one expects more gradual change. The covariance is not a probability or a Morris sensitivity index. [4]')
add('For n training designs, evaluate the kernel between every pair. K has n rows and n columns. With 500 observations, K is 500 by 500. Its diagonal describes prior variance at each training input; off-diagonal entries connect different observations.')
eq('K_ij = k(x_i,x_j);   k_* = [k(x_*,x_1), ..., k(x_*,x_n)]^T')
add('A new trial x_* supplies the vector k_*. GP prediction uses both this vector and K, so it considers relationships among the observations as well as their relationships to the new design. Nearly duplicate observations are not treated as entirely independent discoveries.')
add('The model must handle N as discrete. A continuous RBF equation over the other five inputs alone does not specify the complete mixed-input model. A categorical-aware GP, such as a suitable BoTorch mixed-input model, is a proposed implementation option. Validate its handling of the three counts before production fitting. [2]')

page(7,'Training the GP settings','Training observations and an initial mean/kernel/likelihood configuration.','Fitted hyperparameters and a model checkpoint; no new aerodynamic observations.')
eq('h_best = argmax_h log p(y | X,h)')
add('Here h contains prediction-model settings: length scales, output scale and any fitted noise or mean settings. These are different from turbine parameters x. A common training criterion is the marginal log likelihood. For an exact GP with Gaussian observation noise, it is available in closed form. [5]')
eq('A = K + Sigma_n;   r = y - m(X)')
eq('log p(y|X,h) = -0.5 r^T A^(-1)r - 0.5 log|A| - (n/2)log(2*pi)')
add('The first term measures data agreement relative to covariance. The determinant term accounts for the covariance structure. The fitting procedure changes h to improve the combined score. Software solves linear systems rather than explicitly forming the inverse.')
story.append(flow([('1  Choose settings',['Initial kernel / noise']),('2  Form covariance',['Calculate K and A']),('3  Score observations',['Marginal likelihood']),('4  Differentiate',['Gradients with respect to h']),('5  Adjust settings',['Numerical optimiser']),('6  Retain a fitted GP',['Validate before using it'])],'Training adjusts h while the evaluated turbine inputs and results stay unchanged.'))
add('Gradient-based methods can perform this fitting; BoTorch provides fitting helpers. Optimiser convergence is not a validation certificate. No CAD or aero evaluation occurs for each training step. [1,5]')

page(8,'Prediction, mean and uncertainty','A fitted GP and a new complete input x_*.','Predictive mean mu(x_*), variance s^2(x_*), and batch covariance when requested.')
eq('mu(x_*) = m(x_*) + k_*^T A^(-1) [y - m(X)]')
eq('s^2(x_*) = k(x_*,x_*) - k_*^T A^(-1) k_*')
add('These are latent-function predictions for fixed fitted settings. Predicting a new noisy observation may require an additional observation-noise term. The standard deviation is sqrt(s^2). It describes the model’s distribution at this particular input, not the spread of all training energy values. [3]')
add('A simple exact illustration uses one noiseless observation E = 7 Wh at z = 0.5, constant prior mean 5 Wh, prior standard deviation 1 Wh and RBF length scale 0.2. Its mean is 5 + 2*r, where r = exp[-(z-0.5)^2/(2*0.2^2)]. Its standard deviation is sqrt(1-r^2) Wh. These are teaching assumptions, not project results.')
table([['Trial z','Predicted mean','Model standard deviation'],['0.5','7.00 Wh','0.00 Wh'],['0.6','6.76 Wh','0.47 Wh'],['0.9','5.27 Wh','0.99 Wh']],[110,195,195])
add('The observation constrains nearby predictions. Farther away, this one-observation model returns toward its prior mean and variance. Real multi-input models condition on all their training observations. Zero latent variance in a noiseless teaching example does not establish zero physical error.')

page(9,'Validation and the meaning of confidence','Held-out development observations and predictions from models not fitted to those rows.','Error and uncertainty diagnostics; accept, refit or reconsider model assumptions.')
eq('MAE = mean(|prediction - evaluated_value|)')
eq('RMSE = sqrt(mean((prediction - evaluated_value)^2))')
add('Check energy and ripple separately, in physical units, across blade counts and relevant regions. Inspect residuals, rankings and whether nominal prediction intervals have reasonable coverage. A small training error alone is insufficient.')
add('Uncertainty can be small when observations strongly constrain a prediction, or large where the model is less informed. Its reliability depends on the kernel, observation treatment and training evidence. It is not a guarantee that the physical rotor lies within a stated range. Shared bias in DMS, AC and wake labels can remain invisible to the GP.')
add('If validation is poor, inspect inconsistent labels, outliers, solver failures, unsuitable kernels and inadequate coverage. A larger noise estimate is not automatically the correct repair for an erroneous simulation. Avoid opening the sealed tests repeatedly to choose kernels or acquisition settings.')
add('Output a validation report with errors, plots and accepted limitations, not just a pass flag. Numerical tolerances for accepting the models are still to be defined for our study. Test candidate rankings as well as pointwise errors: a model used for optimisation must identify useful differences between designs.')

page(10,'The Pareto set and hypervolume','Quality-controlled objective observations and a fixed objective transformation.','Current nondominated set and its hypervolume relative to a fixed reference point.')
add('Design A dominates B when A is at least as good in both objectives and better in at least one. For us, more energy is better and less ripple is better. Nondominated designs form the observed Pareto set. It can contain several useful compromises.')
eq('For maximisation: F(x) = [E(x), -J_Q(x)]')
add('For a teaching area calculation, instead use fixed normalised objectives e and smoothness s = 1 - normalised_ripple, so both increase in the preferred direction. A point (0.8,0.6) covers area 0.48 relative to (0,0). Adding (0.9,0.5) extends the trade-off and increases the union to 0.53.')
eq('HV_old = 0.8*0.6 = 0.48;  HV_new = 0.48 + 0.1*0.5 = 0.53')
d=Drawing(500,205);x0,y0,scale=60,30,230
d.add(Rect(x0,y0,.8*scale,.6*scale,fillColor=PALE,strokeColor=BORDER));d.add(Rect(x0+.8*scale,y0,.1*scale,.5*scale,fillColor=HexColor('#B6D3ED'),strokeColor=BLUE))
arrow(d,x0,y0,x0+scale+20,y0);arrow(d,x0,y0,x0,y0+scale*.7)
for x,y,label in [(.8,.6,'existing (0.8, 0.6)'),(.9,.5,'new (0.9, 0.5)')]:
    d.add(Circle(x0+x*scale,y0+y*scale,3,fillColor=BLUE,strokeColor=None));d.add(String(x0+x*scale+9,y0+y*scale,label,fontName='Arial',fontSize=10,fillColor=INK))
d.add(String(100,8,'Normalised energy increases ->',fontName='Arial',fontSize=10,fillColor=NAVY));d.add(String(6,193,'Smoothness increases',fontName='Arial',fontSize=10,fillColor=NAVY));story.append(d)
add('This is an illustrative two-dimensional area, not a physical rotor volume. Choose a reference point worse than the relevant feasible outcomes. Keep its meaning and objective scaling fixed when comparing progress. Hypervolume is the basis for the acquisition score discussed next.')

page(11,'What qLogNEHVI calculates','GP posterior, evaluated baseline inputs, reference point, pending candidates and allowed objective transforms.','A scalar acquisition score for each trial candidate batch.')
add('NEHVI means Noisy Expected Hypervolume Improvement. The q prefix concerns batches. The log formulation improves numerical behaviour. Its job is to score how much evaluating proposed inputs could improve the objective trade-off, accounting for predictive uncertainty and uncertainty in existing objective observations. [6]')
eq('Conceptual score(B) = expectation[HV(P_sample union Y_B) - HV(P_sample)]')
add('B is a batch of trial inputs. Y_B is a sampled set of possible outputs from the GP posterior, and P_sample is a corresponding sampled baseline Pareto set. The difference is the extra dominated objective space. Repeat across posterior samples to estimate expected improvement. The actual qLogNEHVI implementation uses log-space and smooth approximations; it is not simply log of a single predicted area.')
story.append(flow([('1  Trial batch B',['Complete input vectors']),('2  GP posterior',['Possible joint outcomes']),('3  Sample outcomes',['Include baseline uncertainty']),('4  Compare trade-off',['Hypervolume improvement']),('5  Aggregate samples',['Expected improvement idea']),('6  Return score',['Used by the inner search'])],'These posterior samples are mathematical draws, not additional aero simulations.'))
add('The score is neither energy nor a probability of being the global optimum. A high score identifies a potentially useful evaluation. Scores can change after refitting. The function does not split a range into intervals or independently generate CAD parameters.')

page(12,'Multi-start L-BFGS-B: finding new inputs','Acquisition function, continuous bounds, initial points and fixed features.','High-scoring trial inputs, acquisition scores and numerical termination information.')
eq('B_next ≈ argmax_{B in allowed domain} acquisition(B)')
add('A search routine supplies trial combinations to the GPs and acquisition function. Multi-start L-BFGS-B adjusts continuous inputs within their bounds. It uses derivatives of the acquisition calculation, obtained through automatic differentiation, rather than derivatives of the CAD or CFD solver. Multiple starts reduce dependence on a single local solution. [7,8]')
eq('For minimisation, loss(B) = -acquisition(B);  direction ≈ -H_k * gradient(loss)')
add('H_k approximates inverse curvature using limited memory. A line search and bound handling determine the accepted step. This is more sophisticated than one fixed-step gradient-descent formula. A numerical success message does not prove global optimality.')
story.append(flow([('1  Initialise trials',['Within approved bounds']),('2  Predict and score',['GPs -> qLogNEHVI']),('3  Differentiate score',['With respect to inputs']),('4  Adjust inputs',['Bounds + line search']),('5  Repeat per start',['Local stopping checks']),('6  Keep best trials',['Validate geometry later'])],'This loop changes turbine inputs x. GP training changes model settings h.'))
add('For a Monte Carlo acquisition, fix the posterior sampling base draws during an inner optimisation to make a stable sample-average objective. Re-randomising each score call creates a different stochastic problem. BoTorch uses L-BFGS-B for box bounds and SLSQP when explicit additional constraints are passed to that backend. [7,8]')

page(13,'Discrete counts, frozen inputs and a batch of twelve','Count-aware surrogate, active continuous variables, chosen fixed values and already selected/pending inputs.','Twelve complete legal vectors, each with six parameter entries.')
add('The proposed mixed-variable search enumerates N = 2, 3 and 4 rather than differentiating blade count. For each allowed count, fix it during continuous acquisition search and compare the resulting scores. A suitable count-aware GP must represent those choices; the final model class is still to be validated.')
add('For an implementable initial approach, construct the twelve-design batch greedily. At each slot, compare the best continuous searches at the allowed counts, conditioned on the designs already selected for this batch. Add the preferred new vector and repeat. This approximates batch optimisation; it is not a guarantee of the jointly optimal twelve-member set.')
eq('If k_t is frozen: x = [R_g, Phi, a, s_c, k_t_fixed, N]')
add('Keep actual k_t values in historical data. Restrict acquisition proposals to the fixed value before searching. Do not let the search optimise thickness and overwrite it afterwards, because the reported score would then belong to a different design.')
table([['Term','Meaning'],['Batch size q = 12','Twelve designs selected before their new results return'],['15 batches','Up to fifteen outer evaluation/update rounds'],['Inner restart','Another initial point for the cheap acquisition search'],['Posterior sample','A mathematical possible outcome used to estimate the score']],[140,360])
add('Any count may be excluded only through a justified study decision. Count effects are assessed across count groups; within-count Morris paths estimate the five continuous sensitivities, not a direct Morris elementary effect for N.')

page(14,'Duplicates, feasibility and the CAD hand-off','Proposed full vectors, geometry version, bounds and existing evaluated/pending records.','Accepted CAD candidates or typed rejection records and replacement requests.')
add('First decode scaled inputs into physical units. Check fixed values, legal blade counts and complete vectors. Compare with existing designs using declared numerical tolerances. The CAD tolerance and meaningful parameter precision must inform duplicate matching; do not invent a tolerance only to make counts convenient.')
add('A matching geometry may reuse compatible existing cases, but only if operating conditions, polars, label definitions and solver settings match. The same geometry at a new wind speed is a new case rather than a new design. Replace duplicate design proposals when the batch budget calls for twelve distinct new designs.')
add('Build and check the proposed CAD: closed sections, guide correspondence, valid solids, blade spacing, support contacts and fixed outer envelope. Record failures such as loft_failed or envelope_violation. A model score can be excellent for geometry that cannot be built; the GP is not itself a CAD validator.')
add('Initial implementation can keep these hard CAD checks outside the differentiable search. If invalid proposals dominate, improve the feasible parameterisation or add an appropriately validated constraint model. Additional continuous constraints passed directly to the acquisition optimiser may change the numerical method to SLSQP. [7]')
add('The hand-off package includes design ID, all six physical inputs, code/geometry version, CAD paths, polar requirements and the requested operating-case list. Never label a rejected proposal as zero energy or zero ripple simply to fill the training matrix.')

page(15,'Aerodynamic results become observations','Accepted CAD, section data, evaluator configurations and operating scenario.','Quality-controlled raw cases and consistently defined energy/ripple labels.')
add('DMS and mean AC supply mean-performance estimates. The unsteady wake model supplies a torque history. Process complete late revolutions after startup and apply quality checks. A GP trial only becomes a new evaluated observation after this pipeline completes.')
eq('Mean power at fixed speed: P_bar = omega*Q_bar')
eq('Torque_RMS = sqrt(mean((Q(t)-Q_bar)^2))')
add('Our current provisional mean-power combination is equal weighting: P_est = (P_DMS + P_AC + P_wake)/3, at matching conditions. Keep this explicitly provisional and store the three raw predictions. Equal weighting does not establish physical accuracy, and uncertainty shared by all models can remain.')
add('Ripple comes from the unsteady torque history. Do not average it with mean-model quantities. Scenario energy aggregates power using declared durations and an operating policy. Airflow/shaft power does not include generator efficiency or electrical losses unless explicitly added.')
add('Failure handling is part of the data contract: record the stage, settings, attempted retries and reason. Retry a failed case under a controlled rule, or keep its label missing. Updating a solver or polar family requires versioning and may require recalculation for fair comparisons.')
add('Returned observations must include quality status, numerical units and the objective-definition version. Simulated results remain evaluator outputs; calling them observations for BO does not turn them into physical experiments.')

page(16,'Update the models and decide when to stop','New evaluated labels, prior checkpoints, observed Pareto set and remaining budget.','Updated dataset/model checkpoint; next-batch request or a stopping record.')
eq('D_new = D_old union {(x_new, evaluated_y_new)}')
add('Add the evaluated result, not the earlier prediction. Save prediction errors for diagnostics. Refit GP settings and repeat development validation as appropriate. Update the observed Pareto set in a consistent objective space. Keep pending and completed evaluations separate.')
eq('Relative progress g_t = (HV_t - HV_(t-1)) / HV_(t-1)')
add('The proposed review trigger is less than 1% gain for three consecutive batches, together with acceptable validation and evaluator quality. Handle a zero or tiny denominator explicitly. A flat curve may indicate poor data, unsuitable bounds or repeated invalid proposals, rather than a completed search.')
add('The maximum addition budget is 15*12 = 180 accepted new designs under the planned bookkeeping. Record attempted and failed evaluations as additional cost; they do not disappear from runtime accounting. Stop at the budget limit even if a proof of optimality is unavailable.')
add('Freeze the modelling and selection decisions before opening the sixty sealed tests. Use them for an independent assessment. If they prompt retuning, they become development evidence and another independent assessment is needed. Four distinct finalists then go to ten baseline-matched CFD cases; do not silently use those final comparisons to train ensemble weights.')

page(17,'Worked example of one proposed design','A trained development model and a candidate within the approved bounds.','A traceable transition from prediction to evaluated objective record.')
add('Everything in this example is hypothetical. Suppose thickness has been fixed at one and the search proposes x = [124 mm, 128 degrees, 0.15, 1.05, 1.00, 3]. The vector contains every CAD input, even though only four continuous inputs and the permitted count remain active.')
table([['Stage','Example output'],['GP energy prediction','Mean 6.4 Wh; model standard deviation 0.5 Wh'],['GP ripple prediction','Mean 0.028 N m; standard deviation 0.004 N m'],['Acquisition','A score computed relative to the current baseline/Pareto distribution'],['CAD checks','Accepted in this teaching example; full envelope checked'],['Aero evaluation','Energy 6.1 Wh and ripple 0.031 N m'],['Dataset update','Store 6.1 and 0.031 as evaluated labels; preserve predictions for diagnostics']],[140,360])
add('The acquisition score cannot be calculated from the two means alone. It also depends on the posterior distributions, baseline outcomes, reference point and the rest of the proposed batch. A made-up scalar score would not demonstrate qLogNEHVI.')
add('The energy prediction error here is 6.4-6.1 = 0.3 Wh. This single error does not establish calibration of the predicted standard deviation. Check many held-out observations. The candidate may improve one objective, both or neither relative to the actual Pareto set; that determination uses its evaluated labels.')
add('After adding the result, a refitted GP can change predictions elsewhere. We then select another batch using the updated models. The selected design is a useful evaluation candidate, not a guaranteed optimum.')

page(18,'The unresolved label and evaluation budget','The agreed design counts and the chosen definition of an energy label.','A coherent evaluation allocation before fitting production GPs.')
add('The initial plan contains 252 Morris designs followed by 228 space-filling designs, giving 480. Add up to 180 BO designs and 60 sealed tests for a maximum of 720 designs. The later presentation allocates unsteady evaluation to 252 Morris + 180 BO + 60 tests = 492 designs, excluding the 228 space-filling designs.')
add('That allocation supports complete ripple labels for Morris, BO and sealed tests. It does not supply a three-model mean-power label for every space-filling design. We cannot mix a two-model mean on those rows with a three-model mean elsewhere and pretend they are the same objective.')
table([['Option','What changes'],['Use all three-model labels throughout','Run required wake cases for all 720 designs: 4,320 cases at six conditions each'],['Keep the 492-design wake allocation','228 space-filling records remain incomplete for these main targets; use only suitable labels, or develop an explicit auxiliary/multifidelity treatment'],['Choose a different common mean target','Define and validate it consistently before fitting; this is a study change']],[165,335])
add('At the illustrative five-minute wake-case assumption, 492 designs require 246 serial hours; 720 require 360 hours. The additional 228 designs add 114 hours. Pilot timings, polar generation, benchmark calibration, retries and robustness perturbations are extra. These are budget calculations, not measured runtimes.')
add('This guide leaves that decision explicit. It does not claim that every row is ready for both GPs. Sixty sealed designs are evaluation-only even if their labels have already been generated.')

page(19,'Implementation sequence and software interfaces','Approved study definitions and a validated geometry/evaluation pipeline.','A versioned implementation with checks at each hand-off.')
add('The following pseudocode describes intended orchestration. It is not a claim that our production optimiser has been implemented. Candidate geometry validity and the missing-label decision must be closed first.')
code=[
'records = load_versioned_development_records()',
'search = load_bounds_and_accepted_fixed_values()',
'for outer_batch in range(max_batches):',
'    labels = build_consistent_objective_labels(records)',
'    transforms = fit_training_only_transforms(labels)',
'    gp_E, gp_Q = fit_and_validate_GPs(labels, transforms)',
'    acq = build_qLogNEHVI(gp_E, gp_Q, reference, baseline)',
'    chosen = []',
'    while len(chosen) < 12 and proposal_budget_remains:',
'        trials = search_counts_and_continuous_inputs(',
'            acq, fixed_values, pending=chosen, restarts=True)',
'        x = decode_and_check_duplicate(trials, records)',
'        if build_and_check_CAD(x): chosen.append(x)',
'        else: record_typed_failure(x)',
'    evaluated = run_required_aero_cases(chosen)',
'    records.extend(quality_control_and_aggregate(evaluated))',
'    save_data_models_settings_and_progress()',
'    if stopping_review_passes(): break',
'freeze_decisions_then_assess_sealed_tests()',
'select_four_finalists_then_run_ten_CFD_cases()']
story.append(Preformatted('\n'.join(code),ss['CodeG']))
add('BoTorch/GPyTorch are proposed for model fitting and acquisition search. Adapters supply versioned CAD and aerodynamic results. Persist random seeds, package versions, training IDs, label definitions, transforms, model settings, reference point and optimiser diagnostics. Exact API use must be checked against the installed package version.')

page(20,'Output checklist, glossary and source links')
table([['Subpart','Required saved output'],['Data preparation','Full input records, label masks, quality statuses, objective versions'],['Transforms','Training statistics and inverse mapping'],['GP fitting','Model parameters, training IDs and validation evidence'],['Acquisition setup','Reference point, baseline IDs, sampling and pending settings'],['Inner search','Full proposed vectors, score and restart/termination diagnostics'],['CAD / aero','Accepted geometry, raw cases, settings and typed failures'],['Outer update','Evaluated objectives, Pareto set, hypervolume and stopping reason']],[125,375])
add('Posterior: the GP prediction after using observations. Kernel: the covariance rule connecting inputs. Hyperparameters: settings of the GP, not rotor dimensions. Acquisition: the score for choosing an evaluation. Hypervolume: dominated objective-space area/volume. Restart: another initial point for the cheap inner search. Batch: designs chosen before their new evaluations return.')
refs=[('[1] BoTorch workflow','https://botorch.org/docs/getting_started'),('[2] BoTorch model interfaces','https://botorch.readthedocs.io/en/stable/models.html'),('[3] GPyTorch GP regression','https://docs.gpytorch.ai/en/stable/examples/01_Exact_GPs/Simple_GP_Regression.html'),('[4] GPyTorch kernels','https://docs.gpytorch.ai/en/stable/kernels.html'),('[5] Marginal likelihood','https://docs.gpytorch.ai/en/stable/marginal_log_likelihoods.html'),('[6] Acquisition functions','https://botorch.readthedocs.io/en/stable/acquisition.html'),('[7] Candidate generation','https://botorch.readthedocs.io/en/stable/generation.html'),('[8] BoTorch optimisation','https://botorch.org/docs/v0.17.1/optimization')]
for label,url in refs:story.append(Paragraph(escape(label)+': <link href="'+url+'" color="#2E75B6">'+escape(url)+'</link>',ss['SmallG']))
story.append(para('Primary documentation consulted 3 November 2026. Project inputs: designs/approved_parameter_bounds.json and designs/sampling_procedure_locked.json. Numerical examples and implementation choices are explanatory/proposed unless explicitly identified as approved inputs.','SmallG'))

def footer(c,doc):
    c.setStrokeColor(BORDER);c.line(44,39,A4[0]-44,39)
    c.setFont('Arial',8.3);c.setFillColor(HexColor('#5E6D79'));c.drawString(44,25,'VAWT Bayesian optimisation | Proposed workflow and learning guide');c.drawRightString(A4[0]-44,25,str(doc.page))
out=OUT/'VAWT_Bayesian_optimisation_detailed_guide.pdf'
SimpleDocTemplate(str(out),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=34,bottomMargin=55,title='Bayesian optimisation for our VAWT project',author='',subject='Inputs, outputs, Gaussian processes, qLogNEHVI and multi-start L-BFGS-B').build(story,onFirstPage=footer,onLaterPages=footer)
r=PdfReader(out);texts=[p.extract_text() or '' for p in r.pages]
for i in range(1,21):assert any(f'{i}. ' in t for t in texts),i
(QA/'text_readback.txt').write_text('\n\n'.join(texts),encoding='utf-8')
(ROOT/'reports/VAWT_bayesian_guide_content.md').write_text('\n\n'.join(log),encoding='utf-8')
(QA/'validation.json').write_text(json.dumps({'pages':len(r.pages),'section_count':20,'page_word_counts':[len(t.split()) for t in texts]},indent=2))
print(out,'pages:',len(r.pages))
