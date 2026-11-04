"""Apply the approved parameter and equation revision to the imported deck."""
from pathlib import Path
import xml.etree.ElementTree as E
from html import escape

ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'output/presentations/VAWT_parameters_20261102'
D=W/'authoring-svg-flat'
NS='http://www.w3.org/2000/svg'
E.register_namespace('',NS)

def txt(x,y,t,size=24,bold=False,color='#243746'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{"bold" if bold else "normal"}">{escape(t)}</text>'

def replace(n,mapping):
    p=D/f'slide_{n:02}.svg'
    s=p.read_text(encoding='utf-8')
    for a,b in mapping.items(): s=s.replace(a,b)
    p.write_text(s,encoding='utf-8')

def body(n,content):
    p=D/f'slide_{n:02}.svg'; r=E.parse(p).getroot()
    for c in list(r):
        if c.tag.endswith('rect'): continue
        frame=c.get('data-pptx-frame','').split()
        if frame and 150<float(frame[1])<675: r.remove(c)
    for c in E.fromstring(f'<g xmlns="{NS}">{content}</g>'):r.append(c)
    E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)

replace(1,{'the fixed working envelope?':'the allowed working envelope?'})
p=D/'slide_01.svg';s=p.read_text(encoding='utf-8');s=s.replace('</svg>\n','</svg>\n')
# Add the authors in the existing cover footer region.
pos=s.rfind('</svg>');s=s[:pos]+txt(56,655,'Meet Shah (mts8512) · Aditya Saravanagupta (as22404) · Aditya Mourya (at7382)',18,color='#5E6D79')+s[pos:];p.write_text(s,encoding='utf-8')
replace(2,{'Six inputs vary within a fixed working envelope':'Six design inputs share one maximum envelope'})
rows=[('H · blade height','Continuous','Vertical span'),('R_g · guide radius','Continuous','Blade reference-path radius'),('Φ · total twist','Continuous','Angular change over the height'),('s_c · chord scale','Continuous','Chord scale relative to baseline'),('t/c · thickness ratio','Continuous','Thickness relative to local chord'),('N · blade count','2, 3 or 4','Discrete blade arrangement')]
c='<rect x="56" y="175" width="1168" height="48" fill="#F1F5F8"/>'
for x,t in [(72,'Parameter'),(425,'Variable type'),(735,'What it controls')]:c+=txt(x,207,t,25,True,'#16324F')
for i,row in enumerate(rows):
    y=263+i*48
    for x,t in zip((72,425,735),row):c+=txt(x,y,t,24)
c+=txt(56,579,'x = [H, R_g, Φ, s_c, t/c, N]     Five continuous variables + one integer',25,True,'#16324F')
c+=txt(56,617,'Constraints: H ≤ H_max and R_swept(x) ≤ R_max; check the full blade surface.',22)
c+=txt(56,650,'Ranges remain provisional. Fix material and section orientation; thickness control is planned.',20,color='#5E6D79')
body(2,c)
replace(3,{'Solids + fixed envelope':'Solids + envelope limits','Local sections / B-splines':'Recovered arcs / splines'})
replace(4,{'CAD sections will define the parametric geometry':'Recovered curves drive the parametric blade'})
c=''
for x,title in [(56,'1  Section shape'),(654,'2  Guide and placement')]:
    c+='<rect x="'+str(x)+'" y="173" width="570" height="345" fill="#F1F5F8"/>'
    c+=txt(x+18,210,title,28,True,'#16324F')
for y,t in [(253,'C_i(u) = Σ_j B_j,3(u) P_i,j'),(290,'Two analytic arcs + recovered cubic spline'),(331,'a′ = s_c a;  b′ = s_c k_t b'),(369,'k_t = (t/c) / (t/c)_baseline,i'),(411,'i = bottom, middle, top; use local chord axes.'),(455,'Preserve each baseline section’s differences.')]:c+=txt(74,y,t,23)
for y,t in [(253,'s = y/H;   θ(s) = θ_bottom + Φs'),(290,'g(s) = [R_g cos θ, Hs, R_g sin θ]'),(331,'p_i(u) = g(s_i) + Q_i [a′, 0, b′]ᵀ'),(369,'s_i = 0, 0.5, 1;   Φ is in radians.'),(411,'Helix pitch: P = 2πH / |Φ|'),(455,'Q_i sets the recovered section orientation.')]:c+=txt(672,y,t,23)
c+=txt(56,556,'Three profiles + helical guide + recovered connectors → native solid loft',27,True,'#16324F')
c+=txt(56,596,'Baseline guide: R_g = 127.5 mm, H = 410 mm, |Φ| = 123°; P = 1200 mm.',22)
c+=txt(56,630,'Surface reproduction verified; fresh native loft and thickness deformation remain to validate.',21,color='#5E6D79')
c+=txt(56,657,'B: cubic basis; P_i,j: control points; Q_i: rotation. Equations evaluate geometry directly.',18,color='#5E6D79')
body(4,c)
replace(6,{'Five continuous':'Five continuous'})
replace(7,{'to allowable designs':'to envelope-valid designs'})
replace(9,{'rotational speed follows ω = λU/R₀.':'rotational speed follows ω = λU/R_swept for each design.'})
replace(10,{'Use A_ref = 2R₀H₀ for every design.':'Use A_ref = 2R_max H_max for all designs.'})
# Repair the source formula that the importer could not reconstruct.
p=D/'slide_10.svg';s=p.read_text(encoding='utf-8');s=s.replace('QRMS=Q−Q2','Q_RMS = √⟨(Q − ⟨Q⟩)²⟩');p.write_text(s,encoding='utf-8')
(W/'approved_changes.md').write_text('Approved by user: retain 13 slides and design; update six inputs, maximum envelope, equations, names and dependent metrics. Slides 5, 8, 11–13 retained. No narration or animation changes. Thickness deformation and native loft remain planned validation.\n',encoding='utf-8')
print(W)
