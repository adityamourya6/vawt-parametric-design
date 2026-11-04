from pathlib import Path
import xml.etree.ElementTree as E
from html import escape
import re
ROOT=Path(__file__).resolve().parents[1];W=ROOT/'output/presentations/VAWT_slide11_terms_20261103'
ns='http://www.w3.org/2000/svg';E.register_namespace('',ns)
p=W/'authoring-svg-flat/slide_11.svg';r=E.parse(p).getroot()
href=next(e.get('href') for e in r.iter('{'+ns+'}image'))
for c in list(r):r.remove(c)
def text(x,y,t,size=22,bold=False,color='#243746'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{"bold" if bold else "normal"}">{escape(t)}</text>'
s='<rect width="1280" height="720" fill="#FFFFFF"/>'+text(56,55,'II / BAYESIAN OPTIMISATION',18,True,'#2E75B6')+text(56,116,'From observations to the next evaluated designs',36,True,'#16324F')
s+=f'<image href="{href}" x="56" y="158" width="1168" height="333" preserveAspectRatio="xMidYMid meet"/>'
s+=text(56,523,'L-BFGS-B: Limited-memory Broyden-Fletcher-Goldfarb-Shanno with Bounds',21,color='#16324F')
s+=text(56,555,'qLogNEHVI: Noisy Expected Hypervolume Improvement (q: batch size; Log: logarithmic form)',21,color='#16324F')
s+=text(56,599,'Maximum: 15 batches × 12 designs = 180 additions.',24,True,'#16324F')
s+=text(56,631,'Proposed stop: three batches below 1% hypervolume gain, with acceptable validation.',22)
s+=text(56,660,'Keep 60 test designs sealed. A plateau does not prove a global optimum.',21)
s+='<line x1="56" y1="677" x2="1224" y2="677" stroke="#D6DFE7" stroke-width="1"/>'+text(56,700,'Counts and stopping criteria remain proposed study choices.',15,color='#5E6D79')+text(1155,700,'11 / 14',16,color='#5E6D79')
for i,c in enumerate(E.fromstring(f'<g xmlns="{ns}">{s}</g>')):c.set('id',f'terms11-{i}');r.append(c)
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
n=W/'notes/slide_11.md';t=n.read_text(encoding='utf-8');n.write_text(t+' L-BFGS-B expands to limited-memory Broyden-Fletcher-Goldfarb-Shanno with bounds. NEHVI means noisy expected hypervolume improvement; q denotes the batch size and Log the logarithmic formulation.',encoding='utf-8')
(W/'approved_changes.md').write_text('Add full forms of L-BFGS-B and qLogNEHVI to slide 11 as requested. Retain supplied flowchart, budget and stopping criteria. Other slides unchanged.',encoding='utf-8')
t=(ROOT/'tools/render_vawt_revision.mjs').read_text();t=re.sub(r"const root='[^']+';",f"const root='{W.as_posix()}';",t);(ROOT/'tools/render_slide11_terms.mjs').write_text(t)
