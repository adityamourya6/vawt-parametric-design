from pathlib import Path
from html import escape
import xml.etree.ElementTree as E
import re
ROOT=Path(__file__).resolve().parents[1];W=ROOT/'output/presentations/VAWT_slide11_flowchart'
p=W/'authoring-svg-flat/slide_11.svg';ns='http://www.w3.org/2000/svg';E.register_namespace('',ns);r=E.parse(p).getroot()
for c in list(r):r.remove(c)
def text(x,y,t,size=23,bold=False,color='#243746'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{"bold" if bold else "normal"}">{escape(t)}</text>'
s='<rect width="1280" height="720" fill="#FFFFFF"/>'+text(56,55,'II / BAYESIAN OPTIMISATION',18,True,'#2E75B6')+text(56,116,'From observations to the next evaluated designs',36,True,'#16324F')
s+='<image href="../images/bayesian_workflow_attached.png" x="56" y="166" width="1168" height="377" preserveAspectRatio="xMidYMid meet"/>'
s+=text(56,579,'Maximum: 15 batches × 12 designs = 180 additions.',25,True,'#16324F')
s+=text(56,619,'Proposed stop: three batches below 1% hypervolume gain, with acceptable validation.',23)
s+=text(56,654,'Keep 60 test designs sealed. A plateau does not prove a global optimum.',23)
s+='<line x1="56" y1="677" x2="1224" y2="677" stroke="#D6DFE7" stroke-width="1"/>'+text(56,700,'User-provided workflow. Counts and stopping criteria remain proposed study choices.',15,color='#5E6D79')+text(1155,700,'11 / 14',16,color='#5E6D79')
for i,c in enumerate(E.fromstring(f'<g xmlns="{ns}">{s}</g>')):
    c.set('id',f'flowchart11-{i}');r.append(c)
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
(W/'notes/slide_11.md').write_text('The flowchart starts with evaluated observations. We check labels and scales, fit the energy and ripple GPs, then use qLogNEHVI to score trial combinations. Multi-start L-BFGS-B searches for promising inputs. Selected designs go through CAD and aerodynamic evaluation; their results return to the observations. Twelve designs per batch and fifteen batches allow 180 additions. Proposed stopping requires small hypervolume gains and acceptable validation; sixty tests stay sealed.',encoding='utf-8')
(W/'approved_changes.md').write_text('User asked to insert the attached six-stage Bayesian flowchart on slide 11. Replace the old central flowchart with the exact supplied image, preserving readable budget and stopping criteria. Other visible slides unchanged.',encoding='utf-8')
s=(ROOT/'tools/render_vawt_revision.mjs').read_text();s=re.sub(r"const root='[^']+';",f"const root='{W.as_posix()}';",s);(ROOT/'tools/render_slide11_flowchart.mjs').write_text(s)
