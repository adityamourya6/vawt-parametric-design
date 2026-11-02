from pathlib import Path
from lxml import etree as E
import importlib.util,re,json
root=Path(r'C:\Projects\vertical axis windmill cad generator')
p=root/'output/presentations/VAWT_revised13_ppt169_20261101'
spec=importlib.util.spec_from_file_location('base',root/'tools/build_vawt_academic12.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
ns={'s':'http://www.w3.org/2000/svg'}
def settext(t,value):
 for c in list(t):t.remove(c)
 t.text=value

def edit(file,replacements):
 f=p/'svg_output'/file;tree=E.parse(str(f))
 for t in tree.findall('.//s:text',ns):
  value=''.join(t.itertext()).strip()
  if value in replacements:settext(t,replacements[value])
 tree.write(str(f),encoding='utf-8')

# Fix the geometric envelope rather than offering diameter and height to BO.
f=p/'svg_output/02_design_inputs.svg';tree=E.parse(str(f));r=tree.getroot()
rows=[['R · outer radius','Fixed at R₀','Same radial working envelope'],['H · rotor height','Fixed at H₀','Same vertical working envelope'],['σ · solidity','0.8–1.2 σ₀','Blade coverage and loading'],['Φ · helical wrap','0.75–1.25 Φ₀','Loading phase along the height'],['β · pitch offset','β₀ ± 5°','Blade orientation'],['τ · chord taper','−0.20 to +0.20','Chord distribution along the blade'],['a · wrap shape','−0.30 to +0.30','Twist distribution along the blade'],['N · blade count','2, 3 or 4','Blade spacing and rotor loading']]
g=r.find("s:g[@id='design-inputs']",ns)
r.replace(g,E.fromstring(b.table('design-inputs',56,169,[300,290,578],['Quantity','Setting / range','Purpose'],rows,[44]*9)))
for t in r.findall('.//s:text',ns):
 v=''.join(t.itertext()).strip()
 if v=='Eight inputs encode size, loading and blade shape':settext(t,'Six inputs vary within a fixed working envelope')
 elif v.startswith('Seven continuous inputs + blade count N.'):
  settext(t,'Five continuous inputs + N. D₀ = 2R₀; mean chord = σD₀/N.')
 elif v.startswith('A subscript 0 denotes the baseline.'):
  settext(t,'Fixed reference area: A_ref = 2R₀H₀. Keep airfoil, material and construction fixed.')
tree.write(str(f),encoding='utf-8')
edit('01_research_question.svg',{'Can geometry improve energy and smooth torque within the allowed design envelope?':'Can geometry improve energy\nand smooth torque within\nthe fixed working envelope?'})
# Recreate positioned line breaks for the cover paragraph after the wording edit.
f=p/'svg_output/01_research_question.svg';tree=E.parse(str(f));r=tree.getroot()
for t in r.findall('.//s:text',ns):
 if ''.join(t.itertext()).startswith('Can geometry improve energy'):
  parent=t.getparent();new=E.fromstring(b.text(56,375,'Can geometry improve energy\nand smooth torque within\nthe fixed working envelope?',28,b.T,leading=38));parent.replace(t,new)
tree.write(str(f),encoding='utf-8')
edit('03_workflow.svg',{'Eight inputs / CAD rebuild':'Six inputs / CAD rebuild','Reject invalid geometry':'Solids + fixed envelope'})
edit('04_cad_parameterization.svg',{
 'Apply the eight inputs':'Apply the six inputs',
 'Normalized span: s = z/H. Fit radius r₀, chord c₀, wrap θ₀ and pitch β₀.':'Normalized span: s = z/H₀. Fit radius r₀, chord c₀, wrap θ₀ and pitch β₀.',
 'Fit the existing shape first; then apply D, H, σ, Φ, β, τ, a and N.':'Keep H₀ and R₀ fixed; vary σ, Φ, β, τ, a and N.'})
edit('06_data_and_screening.svg',{
 'Eight inputs / valid geometry':'Six inputs / valid geometry',
 '7 continuous inputs → 8 designs per path; repeat separately for N = 2, 3, 4.':'5 continuous inputs → 6 designs per path; repeat separately for N = 2, 3, 4.'})
edit('09_cfd_cases.svg',{'TSR λ = 2 for both speeds; rotational speed follows ω = λU/R.':'TSR λ = 2 for both speeds; rotational speed follows ω = λU/R₀.'})
edit('11_data_budget.svg',{'240 Morris + 240 space-filling':'252 Morris + 228 space-filling'})

# Normalize all design comparisons by the same declared reference working area.
f=p/'svg_output/10_performance_metrics.svg';tree=E.parse(str(f));r=tree.getroot()
old=r.find(".//s:g[@id='metric-2']",ns)
old.getparent().replace(old,E.fromstring(b.formula('metric-2',70,278,600,84,r'C_{P,\mathrm{ref}}=\frac{\bar P}{\frac12\rho A_{\mathrm{ref}}U^3}','C_P,ref = P̄ / (½ρA_ref U³)',30)))
for t in r.findall('.//s:text',ns):
 v=''.join(t.itertext()).strip()
 if v=='Power coefficient':settext(t,'Power coefficient (fixed area)')
 elif v=='Use a consistent declared swept area.':settext(t,'Use A_ref = 2R₀H₀ for every design.')
tree.write(str(f),encoding='utf-8')

# Synchronize the full research plan and its independent-input count.
f=p/'design_spec.md';s=f.read_text(encoding='utf-8')
start=s.index('#### Slide 02 -');end=s.index('#### Slide 03 -')
s=s[:start]+'''#### Slide 02 - 02_design_inputs

- **Audience move**: Distinguish fixed envelope dimensions from the six independent design inputs.
- **Relationships**: membership: five continuous inputs and one blade count; link: fixed R0 and H0 define the reference area and constrain every candidate.
- **Title**: Six inputs vary within a fixed working envelope
- **Core message**: Fix rotor height H0 and outer working radius R0; optimize shape and blade count only.
- **Content**: Fixed H=H0 and R=R0 define the same working cylinder. Reference diameter D0=2R0, area A_ref=2R0H0 and volume V_ref=pi R0^2 H0 remain fixed. Independent inputs are solidity, helical wrap, pitch offset, chord taper, wrap distribution and blade count. Five are continuous and N takes 2,3,4. Radius and height are not optimizer inputs. Check the full generated geometry against the envelope, including blade chord and pitch effects. Use the same reference area for performance normalization; this is a declared envelope-area convention, not a claim that arbitrary blade profiles have identical local projected area.
- **Visualization**: design-inputs table distinguishes two fixed dimensions and six search quantities.
- **Native-ready**: design-inputs=yes
- **Mathematical content**: D_0=2R_0,\\quad A_{\\mathrm{ref}}=2R_0H_0,\\quad \\bar c=\\sigma D_0/N
- **Data class**: scenario — proposed study bounds; envelope dimensions fixed to baseline.

'''+s[end:]
s=s.replace('eight design inputs','six design inputs').replace('Eight inputs','Six inputs').replace('eight-input','six-input').replace('seven continuous parameters','five continuous parameters').replace('Seven continuous inputs','Five continuous inputs').replace('Seven continuous parameters','Five continuous parameters').replace('Seven inputs need eight evaluated designs','Five inputs need six evaluated designs').replace('seven continuous inputs need eight evaluated designs','five continuous inputs need six evaluated designs')
s=s.replace('initial = 240','initial = 252').replace('240 complete-trajectory Morris evaluations + 240 balanced Latin-hypercube/top-up designs','252 complete-trajectory Morris evaluations + 228 balanced Latin-hypercube/top-up designs')
s=s.replace('C_P=\\frac{\\bar P}{\\frac12\\rho A U^3}',r'C_{P,\mathrm{ref}}=\frac{\bar P}{\frac12\rho A_{\mathrm{ref}} U^3}')
s=s.replace('Cp uses the declared projected swept area consistently, including any change in radial shape.','C_P,ref uses the fixed reference working area A_ref=2R0H0 consistently for every design.')
s=s.replace('fitted baseline radius, chord, helical angle and pitch','fitted baseline radius, chord, helical angle and pitch')
s=s.replace('Fit the existing blade shape first and reproduce the baseline before generating variants.','Fit the existing blade shape first and reproduce the baseline before generating variants; H0 and R0 are fixed constraints.')
s+= '\n\nWorking-envelope correction: H0 and R0 are fixed; five continuous factors plus discrete N remain. Balanced initial Morris allocation is 3 blade-count groups x 14 trajectories x 6 points = 252; space-filling allocation is 228 (76 per blade count). The initial 72 unsteady designs may preserve four complete trajectories per blade-count group. Total 480 initial + 180 Bayesian + 60 sealed = 720 remains unchanged.\n'
f.write_text(s,encoding='utf-8')
f=p/'spec_lock.md';s=f.read_text(encoding='utf-8').replace('eight-input research plan','six-input research plan inside fixed height and radius');f.write_text(s,encoding='utf-8')

# Correct the spoken explanation without extending the five-minute allocation.
f=p/'notes/total.md';s=f.read_text(encoding='utf-8')
s=s.replace('within an allowed envelope','within fixed height and radius')
s=re.sub(r'(# 02_design_inputs\n\n).*?(?=\n\n---)',r'\1Height and outer working radius stay fixed at their baseline values. Five continuous inputs control solidity and blade shape; blade count takes two, three or four. Diameter and mean chord are derived. Every candidate must fit the same working cylinder, and comparisons use its fixed reference area. The search bounds still require feasibility checks.',s,flags=re.S)
s=s.replace('The eight inputs then modify those fields.','Six inputs modify shape and blade count while height and outer radius stay fixed.')
s=s.replace('Seven inputs require eight designs per path','Five continuous inputs require six designs per path')
s=s.replace('rotational speed follows wind speed and rotor radius','rotational speed follows wind speed at the same fixed rotor radius')
s=s.replace('through the declared swept area','through the fixed reference working area')
s=s.replace('Initial sampling combines complete Morris trajectories with space-filling designs.','Initial sampling uses two hundred fifty-two Morris designs and two hundred twenty-eight space-filling designs.')
f.write_text(s,encoding='utf-8')
(p/'sources/fixed_envelope_correction.md').write_text('User correction: keep working height and radius constant. Prior slides mistakenly encoded them as variable upper-bound ranges. H0 and R0 are now fixed constraints, with a fixed reference cylinder area and volume. Six independent inputs remain: five continuous plus discrete N. A_ref denotes reference envelope area; a nonlinear radial profile need not have the same actual local projected area. Enforce the complete rotating geometry inside the fixed envelope. Sampling: 3 x 14 x 6 = 252 Morris; 228 LHS; 480 initial total; remaining budgets unchanged.',encoding='utf-8')
print('Fixed-envelope correction applied to slides, notes, plan and sampling allocation.')
