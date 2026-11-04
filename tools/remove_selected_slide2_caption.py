from pathlib import Path
import xml.etree.ElementTree as E
import re
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'output/presentations/VAWT_bounds_review'
p=W/'authoring-svg-flat/slide_02.svg';ns='http://www.w3.org/2000/svg';E.register_namespace('',ns)
r=E.parse(p).getroot()
matches=[c for c in r if c.get('data-pptx-source-ref')=='slide:12']
assert len(matches)==1
assert 'Check the full blade surface' in ''.join(matches[0].itertext())
r.remove(matches[0]);E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
(W/'approved_changes.md').write_text('Remove only the annotated TextBox 12 on DESIGN ENCODING: Check the full blade surface against R_max. Illustrations are schematic, not dimensional. Parameter bounds remain a proposal for user review; not inserted yet.',encoding='utf-8')
s=(ROOT/'tools/render_vawt_revision.mjs').read_text();s=re.sub(r"const root='[^']+';",f"const root='{W.as_posix()}';",s)
(ROOT/'tools/render_bounds_review.mjs').write_text(s)
