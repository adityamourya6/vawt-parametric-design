from pathlib import Path
from html import escape
import xml.etree.ElementTree as E
W=Path(__file__).resolve().parents[1]/'output/presentations/VAWT_updated'
p=W/'authoring-svg-flat/slide_04.svg';ns='http://www.w3.org/2000/svg';E.register_namespace('',ns)
r=E.parse(p).getroot()
for c in list(r):
    f=c.get('data-pptx-frame','').split()
    if c.tag.endswith('text') or (f and 150<float(f[1])<675) or (c.tag.endswith('rect') and c.get('y')!='0'):r.remove(c)
for t in r.iter('{'+ns+'}text'):
    if 'Recovered curves' in (t.text or ''):t.text='CAD equations recovered; generator in progress'
    if (t.text or '').startswith('Source:'):t.text='Source: extracted CAD curves, surface coefficients and native construction audit'
def text(x,y,s,size=22,bold=False):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="#16324F" font-weight="{"bold" if bold else "normal"}">{escape(s)}</text>'
s=''
for x,title in [(56,'RECOVERED FROM THE EXISTING CAD'),(654,'PROPOSED PARAMETRIC EQUATIONS')]:
    s+=f'<rect x="{x}" y="164" width="570" height="383" fill="#F1F5F8"/>'
    s+=text(x+18,198,title,22,True)
left=[(234,'1  Teardrop boundary: two arcs + joining spline',21,True),(266,'Arc: q(α) = o + r[cos α, sin α]',23,False),(296,'Spline: Cᵢ(u) = Σⱼ Bⱼ,₃(u) Pᵢⱼ',23,False),(327,'Recovered control points, knots and arc limits.',20,False),(365,'2  Existing blade surface: tensor B-spline',21,True),(397,'S(u,v) = ΣⱼΣₖ Bⱼ,₃(u) Bₖ,₃(v) Pⱼₖ',22,False),(428,'Two side surfaces; coefficients reproduce CAD.',20,False),(466,'3  Construction guide: baseline helix',21,True),(497,'R_g = 127.5 mm; H₀ = 410 mm; |Φ₀| = 123°',20,False),(527,'P = 2πH₀ / |Φ₀| = 1200 mm per turn',21,False)]
right=[(234,'4  Guide path: size and twist distribution',21,True),(266,'s = y/H₀;  θ = θ_bottom + Φ[s + a s(1−s)]',21,False),(296,'g(s) = [R_g cos θ, H₀s, R_g sin θ]',22,False),(327,'a = 0: uniform helix; |a| < 1: no reversal.',20,False),(365,'5  Section scaling in local chord axes',21,True),(397,'a′ = s_c a_local;   b′ = s_c k_t b_local',21,False),(428,'k_t = (t/c) / (t/c)_baseline,i',21,False),(466,'6  Place sections, then loft with connectors',21,True),(497,'pᵢ(u) = g(sᵢ) + Qᵢ[a′, 0, b′]ᵀ',23,False),(527,'sᵢ = 0, 0.5, 1: bottom, middle, top.',20,False)]
for x,rows in [(74,left),(672,right)]:
    for y,t,z,b in rows:s+=text(x,y,t,z,b)
s+=text(56,582,'PARAMETRIC MODELLING IS STILL ONGOING',28,True)
s+=text(56,616,'Completed: CAD extraction and mathematical surface reproduction.',22)
s+=text(56,648,'Remaining: fresh native loft, parameter changes and geometry validation.',22)
for c in E.fromstring(f'<g xmlns="{ns}">{s}</g>'):r.append(c)
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
(W/'notes/slide_04.md').write_text('The left column contains equations recovered from the current CAD. Each teardrop section is a piecewise boundary formed by two circular arcs and a cubic joining spline. The finished blade side surfaces are represented by tensor product cubic B-splines with extracted coefficients. The original guide has radius 127.5 millimetres, height 410 millimetres and total wrap magnitude 123 degrees, corresponding to a 1200 millimetre helix pitch. The right column shows our proposed generator equations. The guide coefficient redistributes angular wrap while leaving the end angles unchanged. Section coordinates are scaled along chord and thickness axes, then placed using a rotation matrix at three span locations. Here B denotes spline basis functions, P control points, Q section rotations and i the section index. The local coordinate named a_local differs from the guide coefficient a. CAD extraction and mathematical surface reproduction are completed. Parametric modelling is ongoing: the fresh native loft, thickness changes and parameter perturbations still need validation.',encoding='utf-8')
