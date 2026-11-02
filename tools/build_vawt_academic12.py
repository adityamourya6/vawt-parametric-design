from pathlib import Path
import json, sys, html, textwrap
from PIL import ImageFont
P=Path(r'C:\Projects\vertical axis windmill cad generator\output\presentations\VAWT_academic_12_ppt169_20261101')
N='#16324F'; B='#2E75B6'; T='#243746'; G='#5E6D79'; L='#D6DFE7'; S='#F1F5F8'; W='#FFFFFF'
TITLES=[
'Data-driven optimization of a helical VAWT',
'Eight inputs encode size, loading and blade shape',
'Three stages connect evaluation to design selection',
'Each aerodynamic model has a specific job',
'Performance records support sensitivity screening',
'Bayesian components predict and select new designs',
'Every proposed batch returns to the evaluators',
'CFD compares five geometries at two wind speeds',
'Performance is judged against the same baseline',
'Broad screening preserves a small CFD budget',
'The outcome is a supported design recommendation',
'References and declared study assumptions']
SECTIONS=['RESEARCH QUESTION','DESIGN ENCODING','WORKFLOW','I / MODEL EVALUATION','I / MODEL EVALUATION','II / BAYESIAN OPTIMIZATION','II / BAYESIAN OPTIMIZATION','III / CFD EVALUATION','III / CFD EVALUATION','DATA AND COST','CONCLUSIONS','REFERENCES']
FILES=['01_research_question','02_design_inputs','03_workflow','04_aerodynamic_models','05_data_and_screening','06_bayesian_components','07_bayesian_loop','08_cfd_cases','09_performance_metrics','10_data_budget','11_conclusions','12_references']
TIMES=[20,25,20,35,25,35,40,25,30,25,20,0]
CONTENT=[
'Question: can a parameterized helical rotor improve aerodynamic energy and torque smoothness within an allowed envelope? Interacting parameters make exhaustive CFD expensive. This proposal uses broad model evaluation, Bayesian search and targeted CFD; no performance results exist yet.',
'D, H, solidity, helical wrap, pitch offset, chord taper, wrap distribution and blade count. Seven continuous inputs plus N in {2,3,4}. Proposed pilot bounds relative to the baseline. Derived R=D/2 and mean chord=solidity*D/N. Fix airfoil, material and construction assumptions for the campaign; finalize clearances, envelope and structural limits before sampling.',
'Baseline CAD to parametric generator to geometry checks. Valid inputs enter model evaluation and the dataset. Bayesian optimization proposes new parameters, which return through geometry validation and evaluation. Selected finalists and baseline enter final CFD comparison. Generation, validators and optimization remain planned.',
'DMS gives fast mean-performance screening. Mean actuator cylinder gives a second mean-performance estimate. Lifting-line free-vortex-wake evaluation provides Q(t) and torque fluctuation on a subset. DMS and AC are not the torque-ripple evaluator. Retain evaluator identity; calibrate on paired development cases and assess disagreements. QBlade capability for the helical geometry must pass a pilot check.',
'Record geometry parameters and validity, operating conditions, evaluator, mean power, mean torque, Cp, torque histories, ripple, convergence and runtime. Morris screens seven continuous parameters in each blade-count category; compare N separately. Only freeze consistently weak inputs across objectives and conditions. Initial Morris design: 3 blade counts times 10 trajectories times 8 points = 240. 72 unsteady initial cases can preserve 3 whole trajectories per blade count; this is preliminary ripple screening, not evidence that sensitivity has converged.',
'Normalize inputs and standardize objective outputs. Gaussian-process regression models predict energy and ripple with uncertainty; energy can use calibrated steady estimates, while ripple uses unsteady labels. qLogNEHVI selects a constrained multiobjective batch. Enumerate N=2,3,4. Bounds plus geometry validation reject infeasible candidates. GP uncertainty is not total physical-model uncertainty.',
'480 initial designs, at most 15 Bayesian batches of 12 designs for 180 additions, and 60 sealed test designs. Fit GP models, propose candidates, generate and validate, evaluate, append and refit. Failed candidates are logged, not given invented outputs. Stop at budget or consider a practical plateau under 1 percent hypervolume gain over three batches with acceptable validation and small expected gain relative to uncertainty. This is a proposed rule, not proof of convergence.',
'Baseline and four finalists; 4 and 8 m/s at TSR=2; total 10 transient CFD operating-point cases in ANSYS Fluent. Extract Q(t), mean torque, mean aerodynamic power, Cp, torque RMS and flow-field diagnostics. All comparisons use matching conditions. No mesh or solver setup details in the presentation. Numerical sensitivity checks require additional runs.',
'Mean power equals angular speed times mean torque. Cp uses the declared projected swept area consistently, including any change in radial shape. Torque RMS is computed about each case mean after startup. Power gain compares candidate and baseline at each matched operating point. Study objectives: maximize the three-hour energy from 4,6,8 m/s at TSR2; minimize mean of six case-specific torque RMS values from three winds and TSR1.5,2. CFD checks two of those conditions, not the full objective.',
'720 designs = 480 initial + 180 Bayesian + 60 sealed. Initial = 240 complete-trajectory Morris evaluations + 240 balanced Latin-hypercube/top-up designs. Steady = 720*24*2=34560 runs; 24=3 winds times 8 TSRs. Unsteady = (72+180+60)*6=1872 runs on 312 designs. CFD=5*2=10. Assumed serial runtimes 5 seconds, 5 minutes and 10 to 40 hours per case, giving 48,156,100 to400 hours. Total304 to604 serial hours excluding setup, failed runs and refinement. Pilot timing governs expansion; 720 is a checkpoint, not proof of sample adequacy.',
'Choose four finalists for energy, low ripple with energy at least baseline, balanced compromise and robustness under a declared sensitivity criterion. Recommend only feasible designs whose gain is credible against evaluation discrepancy. Deliver parametric CAD, traceable dataset, sensitivity findings, surrogate models and a CFD-checked baseline comparison. No fabrication, annual electrical-energy prediction or global optimality claim.',
'Primary sources: QBlade DMS/AC, LLFVW and VAWT aerodynamic documentation; SALib Morris sampling; BoTorch qLogNEHVI and mixed-variable optimization. Ranges, sampling counts, wind scenario and stopping thresholds are proposed study choices, not results or literature prescriptions.']
REFS=[
('1','QBlade. Steady DMS/AC analysis overview.','https://docs.qblade.org/src/user/bem/dms.html'),
('2','QBlade. Lifting Line Free Vortex Wake; VAWT aerodynamic models.','https://docs.qblade.org/src/theory/aerodynamics/lifting_line/lifting_line.html'),
('3','SALib. Morris sampling and elementary-effects analysis.','https://salib.readthedocs.io/en/latest/api/SALib.sample.morris.html'),
('4','BoTorch. qLogNoisyExpectedHypervolumeImprovement API.','https://botorch.readthedocs.io/en/stable/acquisition.html'),
('5','BoTorch. Mixed-variable acquisition optimization API.','https://botorch.readthedocs.io/en/stable/optim.html')]

def plan():
    P.joinpath('sources').mkdir(exist_ok=True)
    P.joinpath('sources','agreed_brief.md').write_text('# Approved VAWT presentation brief\n\n12 total slides. Five-minute talk plus Q&A. Three presenters; 100 seconds each. White/navy academic template, Arial, 16:9; clear algorithms, duties, inputs and outputs. CFD limited to ten cases, with operating speeds and outputs, no mesh/setup exposition. Research proposal, no invented results.\n\n'+'\n\n'.join(f'## {i+1}. {t}\n{c}' for i,(t,c) in enumerate(zip(TITLES,CONTENT))),encoding='utf-8')
    P.joinpath('sources','references.json').write_text(json.dumps(REFS,indent=2),encoding='utf-8')
    rows=[('Project Name','VAWT academic proposal'),('Canvas Format','ppt169, 1280x720'),('Page Count','12'),('Primary Language','en-US'),('Target Audience','Academic instructors and student peers assessing a data-driven design proposal'),('Communication Intent','Explain design encoding, evaluator responsibilities and a feasible optimization-and-verification procedure'),('Desired Audience Outcome','Understand which algorithms produce data, which select candidates, and how ten CFD cases compare finalists'),('Core Message / Ask / Action','Use inexpensive evaluation and guided search to concentrate CFD on credible candidate designs'),('Delivery Context','Five-minute live talk by three presenters, followed by five-minute Q&A'),('Artifact Afterlife','Editable PPTX and speaker notes for rehearsal and course submission'),('Reading Mode','balanced'),('Content Strategy','Use agreed research plan; distinguish proposed defaults from demonstrated results'),('Design Style','White-and-navy academic engineering diagrams'),('AI Image Acquisition Path','not applicable'),('Generation Mode','continuous'),('Spec Refinement','disabled'),('Speaker Notes','enabled — user-approved presentation plan'),('Custom Animations','disabled — workflow default'),('Narration Audio','disabled — workflow default'),('Created Date','2026-11-01')]
    spec='<!-- ppt-master-schema: design-spec/v1 -->\n# VAWT Academic Proposal - Design Spec\n\n## I. Project Information\n\n| Item | Value |\n| --- | --- |\n'+'\n'.join(f'| {a} | {b} |' for a,b in rows)
    spec+='''

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | PPT 16:9 |
| Dimensions | 1280 x 720 |
| viewBox | `0 0 1280 720` |
| Margins | 56 px horizontal; 40 px vertical |
| Content Area | 56, 158 to 1224, 656 |

## III. Visual Theme

### Theme Style
- **Mode**: custom
- **Mode Behavior**: State the research question, encode the design, distinguish evaluation from search, then explain verification and qualified deliverables.
- **Visual style**: custom
- **Visual Style Behavior**: White background, Arial, navy titles, blue functional emphasis, aligned native diagrams and sparse table rules; no decorative icons.
- **Theme**: Engineering blueprint influence through exact relationships and technical annotations, not decorative grid backgrounds.
- **Tone**: Academic, specific and provisional.

### Color Scheme
| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #FFFFFF | Content field |
| Secondary background | #F1F5F8 | Structural grouping |
| Primary | #16324F | Titles and key numbers |
| Accent | #2E75B6 | Active relationships and focal values |
| Secondary accent | #2E75B6 | Consistent blue emphasis |
| Body text | #243746 | Explanations |
| Secondary text | #5E6D79 | Citations and qualifiers |
| Divider | #D6DFE7 | Table boundaries |

## IV. Typography System

### Font Plan
| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | Bold academic sans | Arial | | sans-serif |
| Body | Neutral academic sans | Arial | | sans-serif |
- **Title stack**: Arial
- **Body stack**: Arial

### Font Size Hierarchy
| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 28 |
| Title | 42 |
| Subtitle | 32 |
| Annotation | 24 |
| Footnote | 16 |
| Lead | 30 |
| Display | 56 |
| Section | 18 |
| Reference | 22 |

## V. Layout Principles

### Deck-wide Direction
- **Hierarchy direction**: Read the specific claim, inspect the dominant exhibit, then connect its outputs to the next process stage.
- **Composition tendency**: Actual CAD beside the opening question; responsibility tables for algorithms; closed-loop diagrams for search; case matrix and equations for CFD.
- **Cross-page continuity**: Section names and the same input-output vocabulary connect the three main parts.
- **Spacing posture**: Variable by semantic burden; large usable exhibits replace unused empty slide fields.
- **Spacing anchors**: Page margin 56; block gap 24; column gutter 36; corner radius 0; body leading 38.

## VI. Icon Usage Specification
- **Primary bundled library**: none

| Icon Path | Suitable Scenarios |
| --- | --- |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline_cad.png | 1024x768 | 1.333 | Show actual baseline helical rotor | CAD preview | Isolate the central rotor beside the research question | adaptive | user | Existing | Native saved thumbnail from verified SolidWorks assembly | native labels | cover |

## IX. Content Outline
'''
    tablekeys={2:'design-inputs',4:'aerodynamic-responsibilities',6:'optimizer-responsibilities',8:'cfd-case-matrix',10:'compute-budget'}
    math={2:r'R=D/2,\quad \bar c=\sigma D/N',9:r'\bar P=\omega\bar Q;\quad C_P=\frac{\bar P}{\frac12\rho A U^3};\quad Q_{\mathrm{RMS}}=\sqrt{\langle(Q-\bar Q)^2\rangle};\quad E_{3h}=\sum_{U\in\{4,6,8\}}\bar P(U,2)(1\,\mathrm h);\quad J_Q=\frac16\sum_{j=1}^{6}Q_{\mathrm{RMS},j}'}
    rel={1:'contrast: energy and ripple objectives; link: rotor inputs affect performance',2:'membership: seven continuous variables and one discrete variable; link: derived chord depends on D, solidity and N',3:'order: geometry, evaluation, dataset, search and final CFD; link: proposed designs return to geometry checks',4:'contrast: different models have distinct evaluation jobs and outputs',5:'order: record data, screen inputs, assess stability and retain or freeze; membership: operate separately within blade-count categories',6:'link: GP predictions and constraints enter the acquisition decision; membership: enumerate three blade counts',7:'order: fit, propose, validate, evaluate, update, refit; link: closed feedback loop',8:'membership: five geometries each have two CFD operating points',9:'contrast: compare candidate and baseline at identical operating points',10:'membership: initial, Bayesian and sealed datasets; link: each fidelity has its declared computational cost',11:'order: Pareto selection, feasibility and CFD support a qualified recommendation',12:'link: cited algorithms map to primary documentation'}
    for i,(t,c) in enumerate(zip(TITLES,CONTENT),1):
        spec+=f'\n#### Slide {i:02d} - {FILES[i-1]}\n\n- **Audience move**: From the previous stage to understanding the purpose and outputs of {SECTIONS[i-1].lower()}.\n- **Relationships**: {rel[i]}\n- **Title**: {t}\n- **Core message**: {c.split(". ")[0]}\n- **Content**: {c}\n'
        if i in tablekeys: spec+=f'- **Visualization**: {tablekeys[i]} semantic table; custom grid with every declared input and output retained.\n- **Native-ready**: {tablekeys[i]}=yes\n'
        if i in math: spec+=f'- **Mathematical content**: {math[i]}\n'
        if i==1: spec+='- **Images**: baseline_cad.png, actual baseline assembly; one factual CAD view.\n- **Cover impact**: State the design question and show the existing rotor without implying measured performance.\n'
        if i in [2,7,8,10]: spec+='- **Data class**: scenario — proposed ranges, operating conditions, counts or runtime assumptions.\n'
        if i==11:spec+='- **Closing impact**: Retain a qualified recommendation and tangible deliverables on screen for Q&A.\n'
    spec+='''
## X. Speaker Notes Requirements
- **Generation**: enabled
- **Filename**: match each SVG filename under notes/
- **Content**: Explain the final visible slides, label all study choices as proposed, and preserve the distinction between simulation predictions and demonstrated results.
- **Total duration**: 300 seconds; presenter 1 slides 1-4, presenter 2 slides 5-7, presenter 3 slides 8-11; slide 12 is reference material.
- **Notes style**: Natural academic speech; no narration audio.
- **Presentation purpose**: Explain the encoded research problem, data plan, optimization and limited CFD comparison.
'''
    P.joinpath('design_spec.md').write_text(spec,encoding='utf-8')
    lock='''<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock

## canvas
- viewBox: 0 0 1280 720
- format: ppt169

## communication
- primary_language: en-US
- audience: Academic instructors and student peers
- objective: Explain the eight-input research plan so the audience can distinguish performance evaluation, Bayesian candidate selection and final CFD comparison.
- core_message: Use broad inexpensive evaluation and guided search to concentrate ten CFD cases on the baseline and four finalists.
- consumption_mode: balanced

## mode
- mode: custom
- mode_behavior: Research question, design encoding, evaluator responsibilities, optimizer mechanism, CFD comparison, budget and qualified deliverables.

## visual_style
- visual_style: custom
- visual_style_behavior: White-and-navy academic engineering layout; Arial; exact editable flowcharts and responsibility tables; blue functional emphasis.

## colors
- background: #FFFFFF
- secondary_bg: #F1F5F8
- primary: #16324F
- accent: #2E75B6
- secondary_accent: #2E75B6
- body_text: #243746
- secondary_text: #5E6D79
- divider: #D6DFE7

## typography
- font_family: Arial
- title_family: Arial
- body_family: Arial
- body: 28
- title: 42
- subtitle: 32
- annotation: 24
- footnote: 16
- lead: 30
- display: 56
- section: 18
- reference: 22

## icons
- library: none
- inventory: none

## images
- baseline: images/baseline_cad.png | source=user | crop=adaptive

## page_rhythm
'''+ '\n'.join(f'- P{i:02d}: '+('anchor' if i in [1,3,7,11] else 'dense' if i in [2,4,6,9,10,12] else 'breathing') for i in range(1,13))+'''

## pptx_structure
- mode: flat

## forbidden
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters
'''
    P.joinpath('spec_lock.md').write_text(lock,encoding='utf-8')
    P.joinpath('validation','planning_decisions.md').write_text('User approved the complete 12-slide white/navy template and requested production. Chat confirmation is retained; no UI receipts are synthesized. Three candidate expressions considered: approved white/navy engineering diagrams (selected for legibility and rubric coverage), full-blue blueprint (rejected: diagram contrast), editorial serif (rejected: approved Arial). Free design: no external reusable workspace. Three presenters confirmed. Geometry contact/clearance issues remain prerequisites, not demonstrated aerodynamic results.',encoding='utf-8')
    P.joinpath('validation','speaking_plan.json').write_text(json.dumps([{'slide':i+1,'presenter':1 if i<4 else 2 if i<7 else 3 if i<11 else None,'seconds':TIMES[i]} for i in range(12)],indent=2),encoding='utf-8')

if __name__=='__main__' and len(sys.argv)==1:
    plan()
    print('Complete design spec, lock and approved source brief written.')

# Native slide authoring: the data, diagrams, equations and tables stay editable.
def esc(s): return html.escape(str(s),quote=True)
def text(x,y,s,size=28,color=T,bold=False,width=None,leading=None,anchor='start'):
    if width:
        f=ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf',size)
        lines=[]
        for para in str(s).split('\n'):
            line=''
            for word in para.split():
                test=(line+' '+word).strip()
                if line and f.getlength(test)>width*.92:
                    lines.append(line);line=word
                else:line=test
            lines.append(line)
    else: lines=str(s).split('\n')
    lead=leading or round(size*1.32)
    spans=esc(lines[0]+' ') + ''.join(f'<tspan x="{x}" dy="{lead}">{esc(v+' ')}</tspan>' for v in lines[1:])
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{"bold" if bold else "normal"}" text-anchor="{anchor}">{spans}</text>'
def rect(x,y,w,h,fill=S,stroke='none',sw=1):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def line(x,y,x2,y2,color=L,width=1,arrow=False):return f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"'+(' marker-end="url(#arrow)"' if arrow else '')+'/>'
def group(id,x,y,w,h,content):return f'<g id="{id}" data-pptx-bounds="{x} {y} {w} {h}">{content}</g>'
def node(x,y,w,h,title,sub='',fill=S):
    return rect(x,y,w,h,fill,L)+text(x+18,y+37,title,28,N,True,width=w-36,leading=35)+(text(x+18,y+h-20,sub,24,G,width=w-36) if sub else '')
def table(key,x,y,widths,headers,rows,heights):
    h=sum(heights);w=sum(widths); fs=28; pad=14
    payload={'schema':'ppt-master.semantic-table.v2','name':key,'x':x,'y':y,'width':w,'height':h,'columns':[],'rows':[],'column_widths':widths,'row_heights':heights,'style':{'font_family':'Arial','font_size':28,'header_font_size':26,'header_fill':S,'header_text':N,'body_fill':W,'body_text':T,'band_row':False},'defaults':{'cell':{'valign':'middle','padding':{'left':pad,'right':pad,'top':5,'bottom':5},'borders':{'left':{'style':'none'},'right':{'style':'none'},'top':{'style':'none'},'bottom':{'style':'solid','color':L,'width':1}}}}}
    visible=''; yy=y
    for r,row in enumerate([headers]+rows):
        rh=heights[r];xx=x;cells=[]
        for j,val in enumerate(row):
            fill=S if r==0 else W; color=N if r==0 else T;bold=r==0
            visible+=rect(xx,yy,widths[j],rh,fill)+line(xx,yy+rh,xx+widths[j],yy+rh,L)
            size=26 if r==0 else 28
            # Explicit line breaks mirror the complete native payload.
            f=ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf',size)
            vs=[]
            for para in str(val).split('\n'):
                cur=''
                for word in para.split():
                    test=(cur+' '+word).strip()
                    if cur and f.getlength(test)>(widths[j]-2*pad)*.92:vs.append(cur);cur=word
                    else:cur=test
                vs.append(cur)
            baseline=yy+(rh-(len(vs)-1)*36)/2+size*.35
            visible+=text(xx+pad,round(baseline,1),'\n'.join(vs),size,color,bold,leading=36)
            cells.append({'text':'\n'.join(vs),'fill':fill,'color':color,'bold':bold,'font_size':size,'align':'l'})
            xx+=widths[j]
        if r==0:payload['columns']=cells
        else:payload['rows'].append(cells)
        yy+=rh
    meta=esc(json.dumps(payload,ensure_ascii=False))
    return f'<g id="{key}" data-pptx-bounds="{x} {y} {w} {h}" data-pptx-replace-with="table"><metadata type="application/json">{meta}</metadata>{visible}</g>'
def formula(key,x,y,w,h,latex,preview,size=30):
    meta=esc(json.dumps({'latex':latex,'display':'block','font_size':size,'color':N,'align':'left'}))
    return f'<g id="{key}" data-pptx-replace-with="formula" data-pptx-x="{x}" data-pptx-y="{y}" data-pptx-width="{w}" data-pptx-height="{h}" data-pptx-bounds="{x} {y} {w} {h}"><metadata type="application/json">{meta}</metadata>{text(x,y+h*.58,preview,size,N)}</g>'
def frame(i,body,cite='',cover=False):
    role='cover' if i==1 else 'ending' if i==11 else 'content'
    defs=f'<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M 0 0 L 8 5 L 0 10 Z" fill="{B}"/></marker></defs>'
    s=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 720" font-family="Arial" font-size="28" data-pptx-page-role="{role}">{defs}<rect id="background" data-pptx-role="background" x="0" y="0" width="1280" height="720" fill="{W}"/>'
    if not cover:s+=group('page-title',56,35,1168,113,text(56,55,SECTIONS[i-1],18,B,True)+text(56,118,TITLES[i-1],42,N,True,leading=46))
    s+=body
    foot=(cite+'  |  ' if cite else '')+'VAWT / RESEARCH PROPOSAL'
    s+=f'<g id="footer" data-pptx-role="footer" data-pptx-bounds="56 677 1168 28">{line(56,677,1224,677)}{text(56,700,foot,16,G)}{text(1224,700,f"{i:02d} / 12",16,G,anchor="end")}</g></svg>'
    P.joinpath('svg_output',FILES[i-1]+'.svg').write_text(s,encoding='utf-8')

def page(i):
    if i==1:
        c=text(56,54,'HELICAL VAWT / DATA-DRIVEN DESIGN',18,B,True)
        c+=text(56,165,'Data-driven design\nof a helical\nVAWT rotor',56,N,True,leading=70)
        c+=text(56,375,'Can geometry improve energy\nand smooth torque within\nthe allowed design envelope?',28,T,leading=38)
        c+=text(56,515,'Interacting inputs make exhaustive CFD expensive.',24,G)
        c+=text(56,575,'Maximize aerodynamic energy',30,B,True)+text(56,620,'Minimize torque fluctuation',30,N,True)
        # The nested viewport transports an editable crop of the actual saved CAD image.
        img='<svg x="820" y="95" width="340" height="550" viewBox="0.341796875 0.1302083333333333 0.33203125 0.7161458333333333" preserveAspectRatio="none"><image href="../images/baseline_cad.png" x="0" y="0" width="1" height="1" preserveAspectRatio="none"/></svg>'
        img+=text(990,650,'Baseline SolidWorks assembly',24,G,anchor='middle')
        b=group('opening-argument',56,35,680,620,c)+group('baseline-cad',760,80,464,585,img)
        frame(i,b,'Proposed method; no simulation results',True)
    elif i==2:
        rows=[['D · diameter','0.8–1.0 D₀','Rotor size and swept area'],['H · height','0.8–1.0 H₀','Swept area and aspect ratio'],['σ · solidity','0.8–1.2 σ₀','Blade coverage and loading'],['Φ · helical wrap','0.75–1.25 Φ₀','Loading phase along the height'],['β · pitch offset','β₀ ± 5°','Blade orientation'],['τ · chord taper','−0.20 to +0.20','Chord distribution along the blade'],['a · wrap shape','−0.30 to +0.30','Twist distribution along the blade'],['N · blade count','2, 3 or 4','Blade spacing and rotor loading']]
        b=table('design-inputs',56,169,[300,290,578],['Input','Pilot range','Purpose'],rows,[44]*9)
        c=text(56,604,'7 continuous + 1 discrete input     R = D/2     Mean chord = σD/N',28,N,True)
        c+=text(56,643,'Fixed airfoil, material and construction; finalize envelope, clearances and stress limits.',24,T)
        frame(i,b+group('encoding-relationships',56,572,1168,90,c),'Subscript 0: baseline; pilot bounds require feasibility checks')
    elif i==3:
        c=''
        for x,w,t,s in [(56,220,'Baseline','Existing CAD'),(320,260,'Parameterize','Helical generator'),(624,260,'CAD checks','Bounds + validity'),(928,296,'Model evaluation','Performance data')]:c+=node(x,195,w,100,t,s)
        for a,b in [(276,320),(580,624),(884,928)]:c+=line(a+4,245,b-8,245,B,2,True)
        c+=node(320,386,260,100,'Bayesian BO','New parameters')+node(928,386,296,100,'Dataset','Evaluated outcomes')
        c+=line(1076,295,1076,378,B,2,True)+line(920,436,588,436,B,2,True)+text(752,420,'Fit and select',24,G,anchor='middle')
        c+=line(450,378,450,303,B,2,True)+text(56,349,'Repeat CAD checks',24,G)
        c+=rect(56,550,1168,100,S)+text(80,590,'Final shortlist',28,N,True)+line(300,598,372,598,B,2,True)+text(398,590,'10 CFD cases',28,N,True)+line(620,598,690,598,B,2,True)+text(718,590,'Baseline comparison',28,N,True)
        c+=text(80,627,'CAD generation, automated evaluators and the optimizer are proposed development work.',24,G)
        frame(i,group('method-architecture',56,170,1168,490,c))
    elif i==4:
        rows=[['DMS\nStreamtube model','Fast mean-performance\nscreening','Mean power, mean torque, C_P'],['AC\nActuator cylinder','Second mean-performance\nestimate','Mean performance and\nDMS/AC disagreement'],['LLFVW\nUnsteady wake','Resolve changing\naerodynamic loading','Torque history Q(t)\nand torque RMS']]
        b=table('aerodynamic-responsibilities',56,180,[300,430,438],['Algorithm / model','Job in our workflow','Recorded outputs'],rows,[50,110,110,110])
        c=text(56,604,'Mean models screen; unsteady evaluation supplies ripple.',30,N,True)
        c+=text(56,644,'Retain model identity; calibrate on paired development cases and benchmark the helical setup.',24,G,width=1168)
        frame(i,b+group('evaluator-boundary',56,574,1168,90,c),'[1, 2] QBlade documentation')
    elif i==5:
        c=rect(56,174,1168,158,S)
        c+=text(76,212,'Design inputs',30,N,True)+text(76,254,'Eight parameters\nGeometry validity',28,T,leading=38)
        c+=line(407,196,407,312,L)+text(435,212,'Conditions / model',30,N,True)+text(435,254,'Wind, TSR, evaluator\nDesign and case IDs',28,T,leading=38)
        c+=line(805,196,805,312,L)+text(835,212,'Outputs / quality',30,N,True)+text(835,254,'Power, torque, ripple\nConvergence, runtime',28,T,leading=38)
        b=group('performance-record',56,170,1168,165,c)
        c=node(56,391,250,112,'Morris','7 inputs')+node(352,391,270,112,'Check stability','Energy + ripple')
        c+=line(314,447,344,447,B,2,True)+line(630,447,675,447,B,2,True)
        c+=text(705,414,'Retain or freeze',30,N,True)+text(705,460,'Freeze only consistently weak inputs\nacross objectives and conditions.',28,T,leading=38)
        c+=text(56,554,'Compare N = 2, 3, 4 separately; preserve complete Morris trajectories.',24,G)
        c+=text(56,617,'Dimensionality begins at eight; reduction is an evidence-based outcome.',28,N,True)
        frame(i,b+group('screening-decision',56,365,1168,294,c),'[3] SALib Morris; freeze decisions require stable sensitivity evidence')
    elif i==6:
        rows=[['Gaussian-process\nregression','Predict each objective\nand uncertainty','Energy and ripple estimates'],['Bounds +\ngeometry checks','Restrict candidates\nto allowable designs','Feasible parameter vectors'],['qLogNEHVI\nAcquisition function','Choose a batch expected\nto improve the trade-off','12 proposed designs'],['Mixed-variable\nsearch','Enumerate blade count;\nsearch continuous inputs','N = 2, 3, 4 retained']]
        b=table('optimizer-responsibilities',56,178,[320,440,408],['Component','Job in our workflow','Output'],rows,[48,92,92,92,92])
        c=text(56,637,'Energy GP: calibrated mean estimates. Ripple GP: unsteady labels.',24,N)
        frame(i,b+group('surrogate-labels',56,607,1168,54,c),'[4, 5] BoTorch; predictive uncertainty is not total physical uncertainty')
    elif i==7:
        c=''
        nodes=[(56,190,340,'1 · Fit GP models','Mean + uncertainty'),(470,190,340,'2 · Propose batch','12 designs / qLogNEHVI'),(884,190,340,'3 · CAD checks','Generate and validate'),(884,413,340,'4 · Evaluate models','Run performance solvers'),(470,413,340,'5 · Update data','Record data and failures'),(56,413,340,'6 · Check stopping','Continue or shortlist')]
        for x,y,w,t,s in nodes:c+=node(x,y,w,108,t,s)
        c+=line(404,244,462,244,B,2,True)+line(818,244,876,244,B,2,True)+line(1054,306,1054,405,B,2,True)
        c+=line(876,467,818,467,B,2,True)+line(462,467,404,467,B,2,True)+line(226,405,226,306,B,2,True)
        c+=text(640,365,'Every proposed design is evaluated before the next update.',28,N,True,anchor='middle')
        c+=text(56,579,'Budget: up to 15 batches × 12 = 180 additions.',28,N,True)
        c+=text(56,620,'Consider stopping after 3 batches below 1% hypervolume gain, with acceptable validation.',24,T)
        c+=text(56,652,'Keep 60 test designs sealed; a plateau alone does not prove convergence.',24,G)
        frame(i,group('optimization-loop',56,170,1168,494,c),'[4] BoTorch; batch count and stopping threshold are proposed study choices')
    elif i==8:
        rows=[['Baseline','1 case','1 case'],['F1 · energy','1 case','1 case'],['F2 · low ripple','1 case','1 case'],['F3 · balanced','1 case','1 case'],['F4 · robust','1 case','1 case']]
        b=table('cfd-case-matrix',56,180,[330,160,170],['Geometry','4 m/s','8 m/s'],rows,[50]*6)
        c=text(760,210,'ANSYS Fluent outputs',32,N,True)+text(760,273,'Torque history Q(t)\nMean torque and power\nTorque RMS and C_P\nFlow-field diagnostics',28,T,leading=49)
        c+=text(760,480,'Match conditions\nagainst the baseline.',30,B,True,leading=40)
        b+=group('cfd-outputs',740,180,484,350,c)
        c=text(56,580,'5 geometries × 2 speeds = 10 cases',42,N,True)+text(56,621,'TSR λ = 2 for both speeds; rotational speed follows ω = λU/R.',28,T)
        frame(i,b+group('cfd-total',56,540,1168,122,c),'Ten operating-point cases; numerical sensitivity studies require additional runs')
    elif i==9:
        eqs=[(177,r'\bar P=\omega\bar Q','P̄ = ωQ̄','Mean aerodynamic power','Mechanical output from the rotor.'),(278,r'C_P=\frac{\bar P}{\frac12\rho A U^3}','C_P = P̄ / (½ρAU³)','Power coefficient','Use a consistent declared swept area.'),(389,r'Q_{\mathrm{RMS}}=\sqrt{\langle(Q-\bar Q)^2\rangle}','Q_RMS = √⟨(Q − Q̄)²⟩','Torque fluctuation','RMS about the case mean after startup.'),(495,r'G_P=100\frac{\bar P_d-\bar P_0}{\bar P_0}\%','G_P = 100 (P̄_d − P̄₀) / P̄₀ %','Power gain over baseline','Compare at the same wind and TSR.')]
        b=''
        for j,(y,latex,preview,label,meaning) in enumerate(eqs):
            c=formula(f'metric-{j+1}',70,y,600,84,latex,preview,30)+text(730,y+27,label,30,N,True)+text(730,y+65,meaning,24,T,width=480)
            b+=group(f'performance-metric-{j+1}',56,y-3,1168,100,c)
        c=text(56,624,'Search targets: maximize 3-hour energy; minimize mean torque RMS across 6 cases.',24,N,True)
        c+=text(56,654,'Study winds: 4, 6, 8 m/s. Ripple TSRs: 1.5 and 2. CFD checks two conditions only.',24,G)
        frame(i,b+group('objective-scenario',56,602,1168,64,c),'Scenario: 1 h per wind at TSR 2; d = design, 0 = baseline, A = projected swept area')
    elif i==10:
        c=text(56,222,'480',56,N,True)+text(200,218,'initial designs',30,N,True)+text(56,263,'240 Morris + 240 space-filling',24,G)
        c+=text(512,222,'180',56,N,True)+text(660,218,'additions',30,N,True)+text(512,263,'15 batches × 12 candidates',24,G)
        c+=text(960,222,'60',56,N,True)+text(1050,218,'sealed',30,N,True)+text(960,263,'Never used for fitting',24,G)
        b=group('design-allocation',56,174,1168,110,c)
        rows=[['DMS + AC','720 × 24 conditions × 2 models','48 h'],['Unsteady wake','312 × 6 conditions = 1,872','156 h'],['Transient CFD','5 geometries × 2 speeds = 10','100–400 h']]
        b+=table('compute-budget',56,315,[270,630,268],['Evaluator','Planned simulation count','Serial estimate'],rows,[48,76,76,76])
        c=text(56,632,'720-design checkpoint. Broad low-cost coverage; targeted higher-fidelity checks.',24,N,True)
        frame(i,b+group('quality-cost-tradeoff',56,608,1168,54,c),'Assume 5 s / 5 min / 10–40 h per case; pilot timing needed; setup and refinement extra')
    elif i==11:
        c=text(56,202,'Four finalist roles',32,N,True)
        for y,t,s in [(266,'Energy leader','Highest credible energy'),(353,'Low-ripple design','Energy at least equal to baseline'),(440,'Balanced compromise','Justified energy–ripple trade-off'),(527,'Robust alternative','Stable under declared sensitivity checks')]:
            c+=text(56,y,t,30,B,True)+text(56,y+36,s,28,T)
        b=group('finalist-roles',56,174,610,408,c)
        c=text(760,202,'Expected deliverables',32,N,True)+text(760,270,'Parametric CAD generator\nTraceable simulation dataset\nSensitivity + surrogate models\nCFD baseline comparison',28,T,leading=60)
        b+=group('project-deliverables',740,174,484,408,c)
        c=rect(56,606,1168,50,S)+text(76,639,'Recommend feasible gains supported by evaluation evidence.',30,N,True)
        frame(i,b+group('closing-takeaway',56,600,1168,62,c),'Proposal only; no global optimum or prototype-performance claim')
    elif i==12:
        c=''
        for j,(num,title,url) in enumerate(REFS):
            y=190+j*77
            c+=text(56,y,f'[{num}] {title}',22,N,True,width=1168,leading=28)+text(56,y+31,url,16,G)
        c+=text(56,607,'Ranges, counts, wind scenarios and stopping thresholds are proposed study choices.',24,N)
        c+=text(56,645,'Primary documentation accessed 01 November 2026. Return to conclusions for Q&A.',24,G)
        frame(i,group('primary-references',56,165,1168,499,c))
    print(f'Authored {FILES[i-1]}.svg')

def pages(start,end):
    for i in range(start,end+1):page(i)

if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='pages':
    pages(int(sys.argv[2]),int(sys.argv[3]))


