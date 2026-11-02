from pathlib import Path
import importlib.util, re, json, shutil
from lxml import etree as E
root=Path(r'C:\Projects\vertical axis windmill cad generator')
old=root/'output/presentations/VAWT_academic_12_ppt169_20261101'
P=root/'output/presentations/VAWT_revised13_ppt169_20261101'
spec=importlib.util.spec_from_file_location('base',root/'tools/build_vawt_academic12.py'); b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
NS={'s':'http://www.w3.org/2000/svg'}
FILES=['01_research_question','02_design_inputs','03_workflow','04_cad_parameterization','05_aerodynamic_models','06_data_and_screening','07_bayesian_components','08_bayesian_loop','09_cfd_cases','10_performance_metrics','11_data_budget','12_conclusions','13_references']
newtitle='CAD sections will define the parametric geometry'
newcontent='Sample blade sections in their local airfoil frames. Fit cubic B-splines for baseline radius, chord, helical angle and pitch as functions of normalized span. Apply the eight design inputs to those fields; rebuild blade surfaces and supporting interfaces. Before varying any input, regenerate the baseline and compare section profiles, dimensions, surface distance and blade-arm-hub-shaft contacts within declared tolerances. This geometry-fitting method is planned, not a completed comparison.'
# The complete revised roster is written before changing any authored slide.
s=(old/'design_spec.md').read_text(encoding='utf-8')
head=s.split('## IX. Content Outline')[0].replace('| Page Count | 12 |','| Page Count | 13 |')
head=head.replace('VAWT Academic Proposal','VAWT Revised Academic Proposal')
head=head.replace('Content field','Content field; repeated proposal footer removed')
blocks=re.findall(r'#### Slide \d+ - .*?(?=\n#### Slide |\n## X\.)',s,re.S)
newblock=f'''#### Slide 04 - 04_cad_parameterization

- **Audience move**: Understand how the existing nonlinear CAD becomes a mathematical geometry before aerodynamic evaluation.
- **Relationships**: order: extract local sections, fit baseline shape fields, apply design inputs and rebuild; contrast: rebuilt baseline is checked against original CAD; membership: blades, arms, hubs and shaft interfaces are checked together.
- **Title**: {newtitle}
- **Core message**: Fit the existing blade shape first and reproduce the baseline before generating variants.
- **Content**: {newcontent}
- **Mathematical content**: f_0(s)=\\sum_i b_i B_{{i,3}}(s),\\quad f_0\\in\\{{r_0,c_0,\\theta_0,\\beta_0\\}}
- **Fact IDs**: scipy-lsq-bspline

'''
blocks.insert(3,newblock)
for i in range(13):
    blocks[i]=re.sub(r'^#### Slide \d+ - .*',f'#### Slide {i+1:02d} - {FILES[i]}',blocks[i],count=1)
blocks[2]=re.sub(r'- \*\*Content\*\*: .*', '- **Content**: Nine-step workflow: baseline CAD, local-section fitting, candidate generation, geometry validity, aerodynamic evaluation, traceable output records, GP/qLogNEHVI search, feasible finalist selection and ten-case CFD comparison. New candidate batches return to geometry generation. Invalid designs are rejected before evaluation; stopping selects finalists.',blocks[2])
blocks[5]=re.sub(r'- \*\*Content\*\*: .*', '- **Content**: Morris elementary-effects screening changes one continuous parameter at a time along sampled paths and records the change in energy and torque ripple. Rank inputs by average absolute effect; variability warns of nonlinear behaviour or interactions. Seven continuous inputs need eight evaluated designs per trajectory, repeated separately for N=2,3,4. Only consistently weak inputs across objectives and conditions may be frozen. Store design, conditions, evaluator identity, outputs and quality records.',blocks[5])
blocks[12]=blocks[12].replace('BoTorch qLogNEHVI and mixed-variable optimization','BoTorch qLogNEHVI and mixed-variable optimization; SciPy cubic B-spline fitting')
tail=s[s.index('## X. Speaker Notes Requirements'):].replace('presenter 1 slides 1-4, presenter 2 slides 5-7, presenter 3 slides 8-11; slide 12','presenter 1 slides 1-5, presenter 2 slides 6-8, presenter 3 slides 9-12; slide 13')
(P/'design_spec.md').write_text(head+'## IX. Content Outline\n\n'+''.join(blocks)+tail,encoding='utf-8')
lock=(old/'spec_lock.md').read_text(encoding='utf-8')
lock=re.sub(r'## page_rhythm\n.*?\n## pptx_structure', '## page_rhythm\n'+ '\n'.join(f'- P{i:02d}: '+('anchor' if i in [1,3,8,12] else 'dense') for i in range(1,14))+'\n\n## pptx_structure',lock,flags=re.S)
(P/'spec_lock.md').write_text(lock,encoding='utf-8')
shutil.copy2(old/'images/baseline_cad.png',P/'images/baseline_cad.png')
(P/'sources'/'revision_comments.md').write_text('User-authorized changes: remove the unnatural design-encoding footer; expand the workflow; explain Morris; insert CAD-to-mathematical-geometry parameterization immediately before aerodynamic model evaluation. Inserted geometry slide increases total from 12 to 13. Three presenters remain allocated 100 seconds each. No new performance results or completed baseline-fit claims.\n\n'+newcontent,encoding='utf-8')
refs=b.REFS+[('6','SciPy. Least-squares cubic B-spline fitting (make_lsq_spline).','https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.make_lsq_spline.html')]
(P/'sources/references.json').write_text(json.dumps(refs,indent=2),encoding='utf-8')
# Retain each original page's native editable content, renumbering the revision.
for j,f in enumerate(sorted((old/'svg_output').glob('*.svg')),1):
    k=j if j<=3 else j+1
    tree=E.parse(str(f));r=tree.getroot()
    foot=r.find("s:g[@id='footer']",NS)
    if foot is not None:
        texts=foot.findall('s:text',NS)
        for t in texts[:-1]:
            value=''.join(t.itertext()).strip()
            keep=value.split('|')[0].strip() if value.startswith('[') else 'Research proposal' if k==1 else ''
            if keep:
                for child in list(t):t.remove(child)
                t.text=keep
            else:foot.remove(t)
        texts[-1].text=f'{k:02d} / 13'
    if k==2:
        for t in r.findall('.//s:text',NS):
            if ''.join(t.itertext()).strip().startswith('7 continuous + 1 discrete input'):
                for child in list(t):t.remove(child)
                t.text='7 continuous + 1 discrete input     R = D/2     Mean chord = σD/N     0 = baseline'
                t.set('font-size','26')
    tree.write(str(P/'svg_output'/f'{FILES[k-1]}.svg'),encoding='utf-8',xml_declaration=False)

# Reuse the approved text/shape functions; all visible revision elements stay native.
t=b.text; g=b.group; line=b.line; node=b.node; rect=b.rect; N=b.N;B=b.B;T=b.T;G=b.G;S=b.S;W=b.W

def frame(i,section,title,body,cite=''):
    defs=f'<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M 0 0 L 8 5 L 0 10 Z" fill="{B}"/></marker></defs>'
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" font-family="Arial" font-size="28" data-pptx-page-role="content">{defs}<rect id="background" data-pptx-role="background" x="0" y="0" width="1280" height="720" fill="{W}"/>'
    svg+=g('page-title',56,35,1168,113,t(56,55,section,18,B,True)+t(56,118,title,42,N,True))
    svg+=body
    svg+=f'<g id="footer" data-pptx-role="footer" data-pptx-bounds="56 677 1168 28">{line(56,677,1224,677)}{t(56,700,cite,16,G) if cite else ""}{t(1224,700,f"{i:02d} / 13",16,G,anchor="end")}</g></svg>'
    (P/'svg_output'/f'{FILES[i-1]}.svg').write_text(svg,encoding='utf-8')

# Expanded nine-step workflow with a candidate feedback path.
c=''
xs=[56,470,884];ys=[183,365,551];ww=340;hh=90
steps=[(0,0,'1 · Baseline CAD','SolidWorks assembly'),(1,0,'2 · Fit shape fields','Local sections / B-splines'),(2,0,'3 · Generate design','Eight inputs / CAD rebuild'),(2,1,'4 · Geometry checks','Reject invalid geometry'),(1,1,'5 · Run aero models','DMS + AC / wake subset'),(0,1,'6 · Store outputs','Power, torque and quality'),(0,2,'7 · Bayesian search','GP models / qLogNEHVI'),(1,2,'8 · Select finalists','Four feasible candidates'),(2,2,'9 · CFD comparison','10 cases against baseline')]
for col,row,title,sub in steps:
    x=xs[col];y=ys[row]
    c+=rect(x,y,ww,hh,S,b.L)+t(x+16,y+33,title,26,N,True)+t(x+16,y+69,sub,22,G)
for x1,x2,y in [(396,470,228),(810,884,228),(884,810,410),(470,396,410),(396,470,596),(810,884,596)]:c+=line(x1+(-8 if x1>x2 else 8),y,x2+(8 if x1>x2 else -8),y,B,2,True)
c+=line(1054,281,1054,357,B,2,True)+line(226,463,226,543,B,2,True)
c+=line(56,596,38,596,B,2)+line(38,596,38,313,B,2)+line(38,313,980,313,B,2)+line(980,313,980,281,B,2,True)
c+=t(550,302,'Continue: propose 12 new designs',22,N,True,anchor='middle')
c+=t(578,532,'When stopping criteria are met',22,G)
frame(3,'WORKFLOW','Each candidate is rebuilt, checked and evaluated',g('detailed-workflow',32,162,1196,496,c))

# CAD-to-equations slide: representation first, then baseline reproduction.
c=''
for x,title,sub in [(56,'Sample CAD sections','Use local airfoil frames'),(470,'Fit cubic B-splines','Radius / chord / angles'),(884,'Rebuild geometry','Apply the eight inputs')]:
    c+=rect(x,183,340,100,S,b.L)+t(x+16,220,title,26,N,True)+t(x+16,262,sub,22,G)
c+=line(404,233,462,233,B,2,True)+line(818,233,876,233,B,2,True)
bod=g('cad-to-parametric-steps',56,170,1168,120,c)
c=t(56,331,'Normalized span: s = z/H. Fit radius r₀, chord c₀, wrap θ₀ and pitch β₀.',26,T)
c+=b.formula('baseline-spline',70,350,1135,88,r'f_0(s)=\sum_i b_i B_{i,3}(s),\quad f_0\in\{r_0,c_0,\theta_0,\beta_0\}', 'f₀(s) = Σ bᵢ Bᵢ,₃(s),    f₀ ∈ {r₀, c₀, θ₀, β₀}',30)
c+=t(56,475,'Fit the existing shape first; then apply D, H, σ, Φ, β, τ, a and N.',26,N,True)
bod+=g('mathematical-geometry',56,305,1168,181,c)
c=t(56,527,'Rebuild connected parts',30,N,True)+t(56,567,'Loft the blades; update arms and hubs\nto follow their interfaces. Retain the\nrotating shaft and fixed base roles.',26,T,leading=36)
bod+=g('part-relationships',56,499,620,166,c)
c=t(740,527,'Compare with baseline CAD',30,N,True)+t(740,567,'At baseline inputs, compare profiles,\ndimensions and surface distances.\nCheck contacts within declared limits.',26,T,leading=36)
bod+=g('baseline-reproduction-gate',720,499,504,166,c)
frame(4,'GEOMETRY PARAMETERIZATION',newtitle,bod,'[6] SciPy: least-squares B-spline fitting; baseline reproduction is a planned check')

# Explain Morris in the evaluator/data context rather than leave a method name unexplained.
c=rect(56,174,1168,135,S)
c+=t(76,211,'Design inputs',30,N,True)+t(76,252,'Eight inputs / valid geometry',24,T)
c+=line(407,196,407,289,b.L)+t(435,211,'Conditions / model',30,N,True)+t(435,252,'Wind / TSR / evaluator ID',24,T)
c+=line(805,196,805,289,b.L)+t(835,211,'Outputs / quality',30,N,True)+t(835,252,'Power / ripple / runtime',24,T)
bod=g('performance-record',56,170,1168,145,c)
c=t(56,363,'Morris screening changes one input at a time along sampled paths.',28,N,True)
for x,title,sub in [(56,'Change one input','Hold the others fixed'),(470,'Measure the effect','Change in energy and ripple'),(884,'Rank sensitivity','Effect size and variability')]:
    c+=rect(x,410,340,98,S,b.L)+t(x+16,447,title,26,N,True)+t(x+16,487,sub,22,G)
c+=line(404,459,462,459,B,2,True)+line(818,459,876,459,B,2,True)
c+=t(56,562,'7 continuous inputs → 8 designs per path; repeat separately for N = 2, 3, 4.',24,G)
c+=t(56,620,'Freeze only weak, stable inputs across both objectives and operating conditions.',28,N,True)
bod+=g('morris-explained',56,335,1168,325,c)
frame(6,'I / MODEL EVALUATION','Morris screening identifies which inputs influence performance',bod,'[3] SALib: Morris elementary-effects sensitivity analysis')

c=''
for j,(num,title,url) in enumerate(refs):
    y=184+j*66
    c+=t(56,y,f'[{num}] {title}',22,N,True)+t(56,y+28,url,16,G)
c+=t(56,622,'Ranges, counts, wind scenarios and stopping thresholds remain proposed study choices.',24,G)
frame(13,'REFERENCES','References',g('primary-references',56,159,1168,500,c))

# One spoken script, divided into equal 100-second presenter blocks.
oldnotes=(old/'notes/total.md').read_text(encoding='utf-8')
oldparts=re.split(r'\n\n---\n\n',oldnotes)
texts=[re.sub(r'^# .*?\n\n','',v, count=1).strip() for v in oldparts]
texts[:4]=[
'We ask whether a helical rotor can produce more aerodynamic energy with smoother torque within an allowed envelope. Interacting inputs make exhaustive CFD expensive, so we combine inexpensive evaluation, Bayesian search and targeted CFD.',
'The eight inputs describe rotor size, solidity, blade shape and blade count. Seven vary continuously, while blade count takes two, three or four. Chord and radius are derived. The zero subscript denotes baseline values; the proposed bounds require feasibility checks.',
'The workflow begins with CAD and fitted shape fields. Every generated design passes geometry checks, aerodynamic evaluation and data recording. Bayesian search proposes new batches, which repeat those steps. Once stopping criteria are met, four finalists join the baseline for ten CFD cases.',
'The aerodynamic methods have distinct jobs. Double multiple streamtube and actuator-cylinder models provide inexpensive mean-performance estimates. An unsteady lifting-line free-vortex-wake model provides changing torque and ripple. Evaluator identity is retained, and the helical setup must pass benchmark and capability checks.'
]
geometry='We will sample sections in the blade’s local frames and fit cubic B-splines for radius, chord and angles along normalized height. The eight inputs then modify those fields. We rebuild blades and supporting interfaces, regenerate the baseline, and compare profiles, dimensions, surface distances and part contacts before accepting any variants.'
texts.insert(3,geometry)
texts[5]='Morris is a sensitivity-screening method. Along each sampled path, we change one continuous input at a time and evaluate the change in energy and ripple. Average absolute effect indicates importance; variability can flag nonlinear behaviour or interactions. Seven inputs require eight designs per path, repeated within each blade-count category. Only consistently weak inputs may be frozen; their number is not predetermined.'
texts[-1]='The references document the evaluators, Morris screening, Bayesian search and B-spline fitting. Our ranges, sampling counts and operating scenarios are proposed choices. The conclusions slide remains the discussion reference during questions.'
(P/'notes/total.md').write_text('\n\n---\n\n'.join(f'# {name}\n\n{note}' for name,note in zip(FILES,texts)),encoding='utf-8')
plan=[{'slide':i+1,'presenter':1 if i<5 else 2 if i<8 else 3 if i<12 else None,'seconds':[15,20,20,25,20,25,35,40,25,30,25,20,0][i]} for i in range(13)]
(P/'validation/speaking_plan.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
(P/'validation/revision_coverage.md').write_text('All four user annotations addressed: recurring proposal footer removed and baseline notation moved into slide 2; slide 3 is a detailed nine-step feedback workflow; slide 6 explicitly defines Morris and its effect ranking; new slide 4 precedes model evaluation and explains CAD sections, cubic B-spline fields, connected part reconstruction and baseline comparison. No completed fit or simulation results claimed. Original white/navy identity retained. Three speakers, 100 seconds each, 13 total slides including references.',encoding='utf-8')
print('Authored revised 13-slide project:',P)
print('Spoken words:',sum(len(re.findall(r'\b\w+\b',v)) for v in texts[:12]))
