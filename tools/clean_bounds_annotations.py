from pathlib import Path
import xml.etree.ElementTree as E
import re
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'output/presentations/VAWT_bounds_clean';p=W/'authoring-svg-flat/slide_02.svg'
ns='http://www.w3.org/2000/svg';E.register_namespace('',ns);r=E.parse(p).getroot()
for ref in ['slide:35','slide:36']:
    matches=[c for c in r if c.get('data-pptx-source-ref')==ref]
    assert len(matches)<=1
    if matches:r.remove(matches[0])
for g in r.iter('{'+ns+'}g'):
    for t in g.findall('{'+ns+'}text'):
        if t.text in ['Thickness k_t','Thickness k_t (t/c)']:
            t.text='Thickness k_t (t/c)'
            f=g.get('data-pptx-frame').split();f[2]='185';g.set('data-pptx-frame',' '.join(f))
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
(W/'approved_changes.md').write_text('User annotation changes: remove source shape 36 (preliminary-range note) and source shape 35 (thickness equation note) from slide 2. Add t/c beside the thickness parameter. Preserve the multiplier k_t and its approved bounds. All other slides unchanged.',encoding='utf-8')
s=(ROOT/'tools/render_vawt_revision.mjs').read_text();s=re.sub(r"const root='[^']+';",f"const root='{W.as_posix()}';",s);(ROOT/'tools/render_bounds_clean.mjs').write_text(s)
