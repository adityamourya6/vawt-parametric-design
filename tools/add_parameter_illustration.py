"""Place the approved six-parameter illustration on slide two."""
from pathlib import Path
import xml.etree.ElementTree as E
W=Path(__file__).resolve().parents[1]/'output/presentations/VAWT_updated'
p=W/'authoring-svg-flat/slide_02.svg'
ns='http://www.w3.org/2000/svg';E.register_namespace('',ns)
r=E.parse(p).getroot()
for c in list(r):
    f=c.get('data-pptx-frame','').split()
    if c.tag.endswith('text') or (f and 150<float(f[1])<675) or (c.tag.endswith('rect') and c.get('y')!='0'):r.remove(c)
for t in r.iter('{'+ns+'}text'):
    if 'Six variables' in (t.text or ''):t.text='Six parameters mapped to the rotor'
def text(x,y,s,size=22):
    t=E.SubElement(r,'{'+ns+'}text',{'x':str(x),'y':str(y),'font-size':str(size),'fill':'#16324F'});t.text=s
text(56,164,'Fixed: H₀ = 410 mm and working-space limit R_max. Guide radius R_g may vary.',23)
E.SubElement(r,'{'+ns+'}image',{'x':'56','y':'184','width':'1168','height':'430','preserveAspectRatio':'xMidYMid meet','href':'../images/six_parameter_illustration.png'})
text(56,642,'Check the full blade surface against R_max. Illustrations are schematic, not dimensional.',21)
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
(W/'notes/slide_02.md').write_text('The diagrams show where our six parameters act. Guide radius moves the blade reference path. Total twist changes the end-to-end angular wrap. The guide-shape coefficient redistributes twist while preserving its endpoints. Chord scale changes section size, while thickness ratio changes its thickness relative to chord. Blade count is discrete. Blade height remains 410 millimetres and every blade surface must remain within the fixed outer limit. These are schematic illustrations.',encoding='utf-8')
