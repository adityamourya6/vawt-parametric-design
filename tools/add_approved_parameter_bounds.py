from pathlib import Path
from html import escape
import xml.etree.ElementTree as E
import json,re
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'output/presentations/VAWT_approved_bounds';D=W/'authoring-svg-flat'
ns='http://www.w3.org/2000/svg';E.register_namespace('',ns)
p=D/'slide_02.svg';r=E.parse(p).getroot()
image=next(e for e in r.iter() if e.tag.endswith('image'))
href=image.get('href')
for c in list(r):r.remove(c)
def text(x,y,s,size=23,bold=False,color='#243746'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{"bold" if bold else "normal"}">{escape(s)}</text>'
s='<rect width="1280" height="720" fill="#FFFFFF"/>'
s+=text(56,55,'DESIGN ENCODING',18,True,'#2E75B6')
s+=text(56,116,'Six parameters and their initial search bounds',36,True,'#16324F')
s+=text(56,164,'Fixed: H₀ = 410 mm and outer working-space limit R_max.',24)
s+=f'<image href="{href}" x="56" y="223" width="612" height="344" preserveAspectRatio="xMidYMid meet"/>'
s+='<rect x="700" y="202" width="524" height="46" fill="#F1F5F8"/>'
for x,t in [(712,'Parameter'),(900,'Baseline'),(1040,'Bounds')]:s+=text(x,232,t,22,True,'#16324F')
rows=[('Guide R_g','127.5 mm','110–130 mm'),('Total twist Φ','123°','90–150°'),('Distribution a','0','−0.4 to +0.4'),('Chord scale s_c','1','0.8–1.2'),('Thickness k_t','1','0.8–1.2'),('Blade count N','3','2, 3 or 4')]
for j,row in enumerate(rows):
    y=283+j*53
    for x,t in zip((712,900,1040),row):s+=text(x,y,t,21)
    s+=f'<line x1="700" y1="{y+16}" x2="1224" y2="{y+16}" stroke="#D6DFE7" stroke-width="1"/>'
s+=text(56,615,'Thickness: (t/c)_new,i = k_t (t/c)_baseline,i. Default k_t = 1 preserves each section.',22)
s+=text(56,650,'Preliminary ranges approved for exploration; CAD feasibility checks still apply.',21,color='#5E6D79')
s+='<line x1="56" y1="677" x2="1224" y2="677" stroke="#D6DFE7" stroke-width="1"/>'+text(1155,700,'02 / 14',16,color='#5E6D79')
for j,c in enumerate(E.fromstring(f'<g xmlns="{ns}">{s}</g>')):
    c.set('id',f'bounds-{j}');r.append(c)
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
p=D/'slide_04.svg';r=E.parse(p).getroot()
for g in r.iter('{'+ns+'}g'):
    for t in g.findall('{'+ns+'}text'):
        if t.text and ('k_t = (t/c)' in t.text or '(t/c)_new,i' in t.text):
            t.text='(t/c)_new,i = k_t (t/c)_baseline,i'
            f=g.get('data-pptx-frame','').split()
            if len(f)==4:f[2]='500';g.set('data-pptx-frame',' '.join(f))
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
n=W/'notes/slide_02.md';n.write_text('Height stays fixed at 410 millimetres and the outer working-space limit is fixed. The approved initial ranges are guide radius 110 to 130 millimetres, wrap 90 to 150 degrees, distribution coefficient minus 0.4 to plus 0.4, and chord and thickness multipliers 0.8 to 1.2. Blade count is two, three or four. These explore radial placement, wrap, twist distribution and section changes around the baseline. Thickness uses a multiplier of each original section’s thickness ratio, so a value of one preserves the section differences. Feasibility checks remain necessary.',encoding='utf-8')
n=W/'notes/slide_04.md';s=n.read_text(encoding='utf-8');s+=' The approved thickness variable is a multiplier of each baseline section’s thickness ratio, not one common absolute ratio. The default multiplier of one preserves the three original section shapes.';n.write_text(s,encoding='utf-8')
bounds={'status':'user-approved preliminary exploration bounds; geometry validity not certified','approved_on':'2026-11-03','fixed_height_mm':410,'outer_radius_limit':'fixed working-space envelope; enforce using full blade geometry','parameters':{'guide_radius_mm':{'baseline':127.5,'bounds':[110,130]},'total_twist_deg':{'baseline':123,'bounds':[90,150]},'twist_distribution':{'baseline':0,'bounds':[-0.4,0.4]},'chord_scale':{'baseline':1,'bounds':[0.8,1.2]},'thickness_ratio_multiplier':{'baseline':1,'bounds':[0.8,1.2],'definition':'(t/c)_new,i = multiplier * (t/c)_baseline,i'},'blade_count':{'baseline':3,'allowed':[2,3,4]}}}
(ROOT/'designs/approved_parameter_bounds.json').write_text(json.dumps(bounds,indent=2),encoding='utf-8')
lockfile=ROOT/'designs/sampling_procedure_locked.json';lock=json.loads(lockfile.read_text());lock['parameter_bounds_file']='approved_parameter_bounds.json';lock['parameters']=['guide_radius','total_twist','twist_distribution','chord_scale','thickness_ratio_multiplier','blade_count'];lock['open_decisions']=[x for x in lock['open_decisions'] if x not in ['numerical bounds','thickness mapping and baseline default convention']];lock['open_decisions'].append('validate accepted parameter bounds and thickness deformation in CAD');lockfile.write_text(json.dumps(lock,indent=2),encoding='utf-8')
(W/'approved_changes.md').write_text('User-approved bounds added on slide 2 alongside the original illustration. Thickness variable is a baseline-section multiplier, with the equation updated on slide 4. Removed caption remains absent. No other visible slide edits planned. Geometry and full-domain feasibility remain unverified.',encoding='utf-8')
s=(ROOT/'tools/render_vawt_revision.mjs').read_text();s=re.sub(r"const root='[^']+';",f"const root='{W.as_posix()}';",s);(ROOT/'tools/render_approved_bounds.mjs').write_text(s)
