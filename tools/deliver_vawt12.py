from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import shutil, json, hashlib
root=Path(r'C:\Projects\vertical axis windmill cad generator\output\presentations\VAWT_academic_12_ppt169_20261101')
src=sorted(f for f in (root/'exports').glob('*.pptx') if not f.name.startswith('~'))[-1]
dst=root.parent/'VAWT_design_proposal_12_slides.pptx'
if dst.exists(): raise RuntimeError('Final destination exists; choose a new filename.')
shutil.copy2(src,dst)
with ZipFile(dst) as z:
    assert z.testzip() is None
    slides=[f for f in z.namelist() if __import__('re').fullmatch(r'ppt/slides/slide\d+\.xml',f)]
    notes=[f for f in z.namelist() if __import__('re').fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',f)]
    ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
    xml=[E.fromstring(z.read(f)) for f in slides]
    result={'slides':len(slides),'notes':len(notes),'native_tables':sum(len(t.findall('.//a:tbl',ns)) for t in xml),'native_equations':sum(len(t.findall('.//m:oMath',ns)) for t in xml),'same_bytes_as_validated_export':hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(dst.read_bytes()).digest(),'final_file':str(dst),'bytes':dst.stat().st_size,'speaker_allocations':{'1':'slides 1-4, 100 seconds','2':'slides 5-7, 100 seconds','3':'slides 8-11, 100 seconds'},'references':'slide 12, outside the spoken five-minute script'}
    assert result['slides']==12 and result['notes']==12 and result['native_tables']==5 and result['native_equations']==4
(root/'validation'/'delivery_receipt.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
