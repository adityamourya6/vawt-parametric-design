from pathlib import Path
import xml.etree.ElementTree as E
W=Path(__file__).resolve().parents[1]/'output/presentations/VAWT_locked_sampling'
p=W/'authoring-svg-flat/slide_06.svg';ns='http://www.w3.org/2000/svg';E.register_namespace('',ns)
r=E.parse(p).getroot()
for c in list(r):
    if c.tag.endswith('text') and c.get('y') in ['548','590','632']:r.remove(c)
def text(x,y,s,size=23):
    t=E.SubElement(r,'{'+ns+'}text',{'id':f'sigma-{len(r)}','x':str(x),'y':str(y),'font-size':str(size),'fill':'#16324F'});t.text=s
def line(x,y,x2,y2):E.SubElement(r,'{'+ns+'}line',{'id':f'sigma-{len(r)}','x1':str(x),'y1':str(y),'x2':str(x2),'y2':str(y2),'stroke':'#16324F','stroke-width':'1.5'})
text(56,517,'14 paths × 6 designs × 3 blade counts = 252 designs.',24)
text(76,578,'σᵢ =',32)
text(155,580,'√',58)
line(190,534,618,534)
text(207,555,'1',20);line(197,562,229,562);text(199,584,'13',20)
text(252,579,'Σ',38);text(263,551,'14',15);text(252,599,'r = 1',15)
text(302,578,'(EEᵢ⁽ʳ⁾ − μᵢ)²',32)
text(702,550,'EEᵢ⁽ʳ⁾: parameter effect in path r',21)
text(702,581,'μᵢ: average signed effect',21)
text(702,612,'13 = 14 − 1: sample standard deviation',21)
text(56,651,'Large σ: effects vary across paths. Calculate separately for each objective and blade count.',22)
E.ElementTree(r).write(p,encoding='utf-8',xml_declaration=True)
n=W/'notes/slide_06.md';s=n.read_text(encoding='utf-8');s+=' Sigma measures how the fourteen elementary effects vary around their signed mean. The denominator is thirteen because sample variance uses fourteen minus one. Calculate it separately for each objective and blade count.';n.write_text(s,encoding='utf-8')
