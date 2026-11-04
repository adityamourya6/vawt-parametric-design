from pathlib import Path
import xml.etree.ElementTree as E
from html import escape
W=Path(__file__).resolve().parents[1]/'output/presentations/VAWT_updated'
D=W/'authoring-svg-flat';ns='http://www.w3.org/2000/svg';E.register_namespace('',ns)
p=D/'slide_02.svg';r=E.parse(p).getroot()
for c in list(r):
    f=c.get('data-pptx-frame','').split()
    if c.tag.endswith('text') or (f and 150<float(f[1])<675) or (c.tag.endswith('rect') and c.get('y')!='0'):r.remove(c)
for t in r.iter('{'+ns+'}text'):
    if 'Six inputs' in (t.text or ''):t.text='Five variables within a fixed working space'
def text(x,y,s,size=24,bold=False):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#16324F" font-weight="{"bold" if bold else "normal"}">{escape(s)}</text>'
s='<rect x="56" y="166" width="1168" height="90" fill="#F1F5F8"/>'
s+=text(74,199,'FIXED: blade height H₀ = 410 mm; allowed working-space radius R_max',25,True)
s+=text(74,237,'Every blade surface must satisfy √(x² + z²) ≤ R_max at every height.',23)
s+=text(72,300,'VARIABLE',23,True)+text(600,300,'ROLE',23,True)
for y,a,b in [(343,'R_g · guide radius','Moves the blade reference path radially'),(387,'Φ · total twist','Changes angular wrap over the fixed height'),(431,'s_c · chord scale','Changes teardrop chord dimensions'),(475,'t/c · thickness ratio','Changes thickness relative to chord'),(519,'N · blade count: 2, 3 or 4','Changes the number of blades')]:
    s+=text(72,y,a)+text(600,y,b,22)
s+=text(56,571,'Four continuous inputs + one discrete input. Height is not an optimisation variable.',24,True)
s+=text(56,611,'R_g is not the working-space radius: larger sections may need a smaller R_g.',22)
s+=text(56,649,'Reject designs that exceed the envelope; retain section closure and valid blade spacing.',21)
for c in E.fromstring(f'<g xmlns="{ns}">{s}</g>'):r.append(c)
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
replacements={'Six inputs':'Five inputs','Six design inputs':'Five design inputs','Six inputs / CAD rebuild':'Five inputs / CAD rebuild','Six inputs / valid geometry':'Five inputs / valid geometry','5 continuous inputs → 6 designs per path':'4 continuous inputs → 5 designs per path','252 Morris + 228 space-filling':'240 Morris + 240 space-filling','six inputs':'five inputs'}
for i in [3,6,11]:
    p=D/f'slide_{i:02}.svg';s=p.read_text(encoding='utf-8')
    for a,b in replacements.items():s=s.replace(a,b)
    p.write_text(s,encoding='utf-8')
(W/'notes/slide_02.md').write_text('Blade height stays fixed at 410 millimetres. The working cylinder has a fixed maximum radius. The five design variables are guide radius, total twist, chord scale, thickness ratio and blade count. Guide radius locates the blade reference path and differs from the outer envelope radius. Changing the teardrop section may require moving the guide inward. Reject designs whose surfaces exceed the envelope. Thickness deformation remains subject to geometry validation.',encoding='utf-8')
(W/'notes/slide_06.md').write_text('Morris screening uses four continuous inputs and five designs per path. Run sixteen paths separately for each of three blade counts, giving 240 screening designs. Combine these with 240 space filling designs to retain an initial budget of 480.',encoding='utf-8')
