"""Typeset and verify the detailed workflow learning report."""
from pathlib import Path
from html import escape
import re
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf';OUT.mkdir(exist_ok=True)
SRC=ROOT/'reports/VAWT_workflow_learning_report.md'
for name,file in [('Arial','arial.ttf'),('ArialBold','arialbd.ttf')]:pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
ss=getSampleStyleSheet()
ss.add(ParagraphStyle(name='ReportBody',fontName='Arial',fontSize=12,leading=17.7,spaceAfter=14,textColor=HexColor('#243746')))
ss.add(ParagraphStyle(name='Chapter',fontName='ArialBold',fontSize=21,leading=26,spaceAfter=19,textColor=HexColor('#16324F'),keepWithNext=True))
ss.add(ParagraphStyle(name='Kicker',fontName='ArialBold',fontSize=10,leading=13,spaceAfter=12,textColor=HexColor('#2E75B6')))
ss.add(ParagraphStyle(name='CoverTitle',fontName='ArialBold',fontSize=31,leading=37,spaceAfter=18,textColor=HexColor('#16324F')))
ss.add(ParagraphStyle(name='Ref',parent=ss['ReportBody'],fontSize=9.4,leading=13.5,spaceAfter=10,splitLongWords=True))
ss.add(ParagraphStyle(name='Flow',parent=ss['ReportBody'],fontName='ArialBold',fontSize=12,leading=19,backColor=HexColor('#F1F5F8'),borderPadding=12,spaceBefore=9,spaceAfter=23))

def clean(s):return s.replace('–','-').replace('—','-').replace('’',"'")
def markup(s):
    s=escape(clean(s))
    return re.sub(r'(https://[^\s]+)',lambda m:'<link href="'+m.group(1)+'" color="#2E75B6">'+m.group(1)+'</link>',s)
raw=SRC.read_text(encoding='utf-8')
intro,*chapters=re.split(r'(?m)^## ',raw)
story=[Paragraph('RESEARCH WORKFLOW / LEARNING EDITION',ss['Kicker']),Paragraph('Understanding the VAWT<br/>design workflow',ss['CoverTitle']),Paragraph('From reference CAD to a supported design recommendation',ss['ReportBody'])]
for p in intro.split('\n\n')[1:]:story.append(Paragraph(markup(p),ss['ReportBody']))
diagram=Drawing(490,215)
nodes=[(0,135,'1  Reference CAD','Recover equations'),(170,135,'2  Generate geometry','Apply six parameters'),(340,135,'3  Geometry gates','Accept or reject'),(340,45,'4  Evaluate','DMS / AC / wake'),(170,45,'5  Learn','Dataset + GP models'),(0,45,'6  Propose','Acquisition search')]
for x,y,title,sub in nodes:
    diagram.add(Rect(x,y,150,58,fillColor=HexColor('#F1F5F8'),strokeColor=HexColor('#D6DFE7')))
    diagram.add(String(x+10,y+35,title,fontName='ArialBold',fontSize=11,fillColor=HexColor('#16324F')))
    diagram.add(String(x+10,y+16,sub,fontName='Arial',fontSize=10,fillColor=HexColor('#243746')))
for x1,y1,x2,y2 in [(150,164,170,164),(320,164,340,164),(415,135,415,103),(340,74,320,74),(170,74,150,74)]:
    diagram.add(Line(x1,y1,x2,y2,strokeColor=HexColor('#2E75B6'),strokeWidth=1.5))
    if x2>x1:pts=[x2,y2,x2-6,y2+3,x2-6,y2-3]
    elif x2<x1:pts=[x2,y2,x2+6,y2+3,x2+6,y2-3]
    else:pts=[x2,y2,x2-3,y2+6,x2+3,y2+6]
    diagram.add(Polygon(pts,fillColor=HexColor('#2E75B6'),strokeColor=None))
diagram.add(String(0,20,'Repeat from step 2; at stopping, shortlist four finalists for 10 CFD cases.',fontName='Arial',fontSize=10,fillColor=HexColor('#16324F')))
story.extend([Spacer(1,10),diagram])
story.append(Paragraph('Reading map: geometry (1-7), aerodynamic evaluation and data (8-15), optimisation (16-19), final comparison, implementation and worked example (20-23), references (24).',ss['Ref']))
for chapter in chapters:
    title,body=chapter.split('\n',1)
    story.extend([PageBreak(),Paragraph('VAWT / METHOD AND IMPLEMENTATION',ss['Kicker']),Paragraph(markup(title),ss['Chapter'])])
    for para in body.strip().split('\n\n'):
        style=ss['Ref'] if title.startswith('24.') else ss['ReportBody']
        if para.startswith('FLOW:'):style=ss['Flow']
        story.append(Paragraph(markup(para.replace('FLOW: ','')),style))
def footer(c,doc):
    c.setStrokeColor(HexColor('#D6DFE7'));c.line(44,40,A4[0]-44,40)
    c.setFont('Arial',8.5);c.setFillColor(HexColor('#5E6D79'))
    c.drawString(44,26,'VAWT workflow | Geometry reproduction completed; parametric generator ongoing')
    c.drawRightString(A4[0]-44,26,str(doc.page))
out=OUT/'VAWT_detailed_workflow_learning_report.pdf'
SimpleDocTemplate(str(out),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=35,bottomMargin=55,title='Understanding the VAWT design workflow',author='',subject='CAD parameterisation, aerodynamic evaluation and Bayesian optimisation').build(story,onFirstPage=footer,onLaterPages=footer)
r=PdfReader(out)
texts=[p.extract_text() or '' for p in r.pages]
for i in range(1,25):assert any(re.search(r'\b'+str(i)+r'\. ',t) for t in texts),i
assert all(len(t)>180 for t in texts)
(OUT/'workflow_report_validation.txt').write_text(f'Pages: {len(r.pages)}\nAll 24 numbered chapters present.\n'+'\n'.join(f'Page {i+1}: {len(t.split())} words; '+t[:100].replace('\n',' ') for i,t in enumerate(texts)),encoding='utf-8')
print(out,'pages:',len(r.pages))
