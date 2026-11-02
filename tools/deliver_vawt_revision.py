from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import shutil,re,json,hashlib
p=Path(r'C:\Projects\vertical axis windmill cad generator\output\presentations\VAWT_revised13_ppt169_20261101')
src=sorted(f for f in (p/'exports').glob('*.pptx') if not f.name.startswith('~'))[-1]
with ZipFile(src) as z:
 assert z.testzip() is None
 slides=[n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)]
 notes=[n for n in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)]
 ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
 xml=[E.fromstring(z.read(n)) for n in slides]
 alltext=' '.join(''.join(t.itertext()) for r in xml for t in r.findall('.//a:t',ns))
 assert len(slides)==13 and len(notes)==13
 assert 'VAWT / RESEARCH PROPOSAL' not in alltext
 assert 'Morris screening changes one input at a time' in alltext
 assert 'Sample CAD sections' in alltext
 tables=sum(len(r.findall('.//a:tbl',ns)) for r in xml)
 math=sum(len(r.findall('.//m:oMath',ns)) for r in xml)
 assert tables==5 and math==5
original=p.parent/'VAWT_design_proposal_12_slides.pptx'
backup=p/'sources'/'reviewed_original_12_slides.pptx'
if original.exists() and not backup.exists():shutil.copy2(original,backup)
final=p.parent/'VAWT_design_proposal_revised.pptx'
shutil.copy2(src,final)
shutil.copy2(src,original)
assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(final.read_bytes()).digest()
receipt={'slides':13,'notes':13,'tables':tables,'editable_equations':math,'five_minute_allocation_seconds':[100,100,100],'presenter_slides':['1-5','6-8','9-12'],'references_slide':13,'output':str(final),'annotated_original_updated':str(original),'original_backup':str(backup),'size':final.stat().st_size}
(p/'validation/delivery_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps(receipt,indent=2))
