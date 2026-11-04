from pathlib import Path
import re
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'output/presentations/VAWT_speaker_pack'
OUT=ROOT/'output/pdf';OUT.mkdir(exist_ok=True)
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Speech',fontName='Helvetica',fontSize=12,leading=18,spaceAfter=13,textColor=HexColor('#243746')))
styles.add(ParagraphStyle(name='Cue',fontName='Helvetica-Bold',fontSize=11,leading=14,spaceBefore=10,spaceAfter=7,textColor=HexColor('#2E75B6'),keepWithNext=True))
styles.add(ParagraphStyle(name='Part',fontName='Helvetica-Bold',fontSize=20,leading=25,spaceAfter=9,textColor=HexColor('#16324F')))
parts=[('01_Meet_Shah.md','Part 1: Problem and parametric geometry','Slides 1-4 | Target 1 minute 45 seconds'),('02_Aditya_Saravanagupta.md','Part 2: Evaluation and optimisation','Slides 5-8 | Target 1 minute 40 seconds'),('03_Aditya_Mourya.md','Part 3: CFD and expected outcomes','Slides 9-12 | Target 1 minute 25 seconds')]
story=[]
for k,(name,title,timing) in enumerate(parts):
    if k:story.append(PageBreak())
    story.extend([Paragraph('VAWT PRESENTATION SCRIPT',styles['Cue']),Paragraph(title,styles['Part']),Paragraph(timing,styles['Speech']),Spacer(1,8)])
    content=(SRC/name).read_text(encoding='utf-8')
    sections=re.split(r'(?m)^## ',content)[1:]
    for section in sections:
        cue,body=section.split('\n',1)
        body=body.strip().replace('Aditya will explain their evaluation.','the next section will explain their evaluation.').replace('Aditya Mourya will explain how we compare the finalists.','the final section will explain how we compare the finalists.')
        cue=cue.replace('—','-').replace('–','-')
        body=body.replace('’',"'").replace('–','-').replace('—','-')
        story.extend([Paragraph(escape(cue),styles['Cue']),Paragraph(escape(body),styles['Speech'])])
def footer(c,doc):
    c.setStrokeColor(HexColor('#D6DFE7'));c.line(48,43,A4[0]-48,43)
    c.setFillColor(HexColor('#5E6D79'));c.setFont('Helvetica',9)
    c.drawString(48,29,'VAWT presentation | Planned duration: 4:50 + 0:10 buffer')
    c.drawRightString(A4[0]-48,29,str(doc.page))
p=OUT/'VAWT_combined_presentation_speech.pdf'
SimpleDocTemplate(str(p),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=38,bottomMargin=58,title='VAWT Presentation Speech',author='').build(story,onFirstPage=footer,onLaterPages=footer)
r=PdfReader(p);text='\n'.join(pg.extract_text() for pg in r.pages)
assert len(r.pages)==3,len(r.pages)
assert not any(s in text for s in ['Meet Shah','Aditya','mts8512','as22404','at7382'])
assert all(f'Slide {i} ' in text for i in range(1,13))
print(p,'pages:',len(r.pages),'names absent, slides 1-12 included')
