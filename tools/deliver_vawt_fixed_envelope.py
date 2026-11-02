from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import re,json,shutil,hashlib
p=Path(r'C:\Projects\vertical axis windmill cad generator\output\presentations\VAWT_revised13_ppt169_20261101')
src=sorted(f for f in (p/'exports').glob('*.pptx') if not f.name.startswith('~'))[-1]
with ZipFile(src) as z:
 assert z.testzip() is None
 slides=sorted((n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)),key=lambda n:int(re.search(r'(\d+)\.xml',n).group(1)))
 notes=sorted((n for n in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)),key=lambda n:int(re.search(r'(\d+)\.xml',n).group(1)))
 ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
 records=[]
 for n in slides+notes:
  r=E.fromstring(z.read(n));s=' '.join(''.join(t.itertext()) for t in r.findall('.//a:t',ns))
  if re.search(r'\b(?:seven continuous|7 continuous|seven inputs|7 inputs|eight inputs|8 inputs|240 Morris|240 space-filling)\b',s,re.I):raise AssertionError('Stale parameter statement in '+n+': '+s)
  records.append((n,s))
 assert len(slides)==len(notes)==13
 assert 'Fixed at R₀' in records[1][1] and 'Fixed at H₀' in records[1][1]
 assert '252 Morris + 228 space-filling' in records[10][1]
 assert '5 continuous inputs' in records[5][1] and '6 designs per path' in records[5][1]
original=p.parent/'VAWT_design_proposal_revised.pptx'
backup=p/'sources/before_fixed_envelope_13_slides.pptx'
if original.exists() and not backup.exists():shutil.copy2(original,backup)
final=p.parent/'VAWT_design_proposal_fixed_envelope.pptx'
for target in [final,original,p.parent/'VAWT_design_proposal_12_slides.pptx']:shutil.copy2(src,target)
assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(final.read_bytes()).digest()
receipt={'slides':13,'notes':13,'fixed_dimensions':['H=H0','R=R0'],'continuous_inputs':['solidity','helical_wrap','pitch_offset','chord_taper','wrap_distribution'],'discrete_input':'N in {2,3,4}','total_independent_inputs':6,'Morris_points_per_trajectory':6,'initial_Morris_designs':252,'initial_space_filling_designs':228,'total_initial':480,'Bayesian_additions':180,'sealed_tests':60,'total_design_budget':720,'CFD_cases':10,'stale_parameter_statements':0,'final':str(final)}
(p/'validation/fixed_envelope_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps(receipt,indent=2))
