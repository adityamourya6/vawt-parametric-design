from pathlib import Path
import xml.etree.ElementTree as E
W=Path(__file__).resolve().parents[1]/'output/presentations/VAWT_updated'
D=W/'authoring-svg-flat';ns='http://www.w3.org/2000/svg';E.register_namespace('',ns)
p=D/'slide_02.svg';r=E.parse(p).getroot()
for t in r.iter('{'+ns+'}text'):
    s=t.text or ''
    if s=='Five variables within a fixed working space':t.text='Six variables within a fixed working space'
    if t.get('y') in ['343','387','431','475','519']:
        t.set('y',str(335+(['343','387','431','475','519'].index(t.get('y')))*38))
    if s.startswith('Four continuous inputs'):t.text='Five continuous inputs + blade count. Height remains fixed.';t.set('y','584')
    if s.startswith('R_g is not'):t.set('y','618')
for x,s in [(72,'a · guide-shape coefficient'),(600,'Redistributes twist along the height')]:
    t=E.SubElement(r,'{'+ns+'}text',{'x':str(x),'y':'525','font-size':'22','fill':'#16324F'});t.text=s
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
repl={'5 inputs / CAD rebuild':'6 inputs / CAD rebuild','5 inputs / valid geometry':'6 inputs / valid geometry','4 continuous inputs → 5 designs per path':'5 continuous inputs → 6 designs per path','240 Morris + 240 space-filling':'252 Morris + 228 space-filling','θ(s) = θ_bottom + Φs':'θ(s) = θ_bottom + Φ[s + a s(1−s)]','Helix pitch: P = 2πH / |Φ|':'a = 0: helix, P = 2πH / |Φ|','Q_i sets the recovered section orientation.':'|a| < 1 keeps angular progression monotonic.'}
for i in [3,4,6,11]:
    p=D/f'slide_{i:02}.svg';s=p.read_text(encoding='utf-8')
    for a,b in repl.items():s=s.replace(a,b)
    # Give the longer guide equation adequate space without a font reduction.
    s=s.replace('θ(s) = θ_bottom + Φ[s + a s(1−s)]','θ = θ₀ + Φ[s + a s(1−s)]')
    p.write_text(s,encoding='utf-8')
(W/'notes/slide_02.md').write_text('Blade height stays fixed at 410 millimetres and the allowed working-space radius stays fixed. The six variables are guide radius, total twist, chord scale, thickness ratio, blade count and guide-shape coefficient. The coefficient redistributes twist along the height without changing either end angle. Full surface checks enforce the envelope.',encoding='utf-8')
(W/'notes/slide_06.md').write_text('Morris screening uses five continuous inputs and six designs per path. Fourteen paths for each of three blade counts give 252 designs. Add 228 space filling designs for 480 initial designs.',encoding='utf-8')
p=W/'notes/slide_04.md';s=p.read_text(encoding='utf-8');s+=' The proposed guide-shape coefficient is zero for the baseline helix. A nonzero coefficient changes the distribution of twist, so the guide has varying local pitch. Restrict its magnitude below one for monotonic angular progression. This extension still needs implementation and validation.';p.write_text(s,encoding='utf-8')
