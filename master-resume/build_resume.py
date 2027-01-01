"""Render the single canonical master resume PDF at the repository root (ReportLab)."""
from pathlib import Path
import re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, PageBreak
ROOT=Path(__file__).resolve().parent
# Use DejaVu on Linux; use Calibri on Windows when available.
font_sets=[
 (Path('/usr/share/fonts/truetype/dejavu'),('DejaVuSans.ttf','DejaVuSans-Bold.ttf','DejaVuSans-Oblique.ttf')),
 (Path('C:/Windows/Fonts'),('calibri.ttf','calibrib.ttf','calibrii.ttf')),
]
for folder,files in font_sets:
 if all((folder/f).is_file() for f in files):
  for name,file in zip(('Body','Bold','Italic'),files):
   pdfmetrics.registerFont(TTFont(name,str(folder/file)))
  break
else:
 raise RuntimeError('Install DejaVu Sans or Calibri fonts before generating the resume.')
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Italic')
navy=colors.HexColor('#18334A'); ink=colors.HexColor('#242C33'); muted=colors.HexColor('#4D5965')
def sty(name,fs,leading,font='Body',color=ink,sa=0,sb=0,**kw): return ParagraphStyle(name,fontName=font,fontSize=fs,leading=leading,textColor=color,spaceAfter=sa,spaceBefore=sb,**kw)
styles={'name':sty('Name',22,26,'Bold',navy,2),'header':sty('Header',10,13,'Bold',navy,4),'contact':sty('Contact',9,12,'Body',muted,2),'section':sty('Section',10.5,13,'Bold',navy,3,7,keepWithNext=True),'body':sty('Body',9.1,12,'Body',ink,3),'bullet':sty('Bullet',9.1,11.9,'Body',ink,2,leftIndent=12,firstLineIndent=-10),'job':sty('Job',9.2,12,'Bold',ink,2,5,keepWithNext=True)}
def transform(s):
 s=escape(s.replace('—','-').replace('–','-'))
 s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
 s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2" color="#225A80"><u>\1</u></link>',s)
 s=re.sub(r'\*([^*]+)\*',r'<i>\1</i>',s)
 return s
def para(s,k='body'):return Paragraph(transform(s),styles[k])
lines=(ROOT/'Jason_Duran_Dutton_Master_Resume.md').read_text(encoding='utf-8').splitlines()
story=[]
for n,l in enumerate(lines):
 if not l.strip():continue
 if l.startswith('# '):story.append(para(l[2:],'name'))
 elif n==1:story.append(para(l,'header'))
 elif l.startswith('Castlewood') or l.startswith('[Research portfolio]'): 
  story.append(para(l,'contact'))
  if l.startswith('[Research portfolio]'):story.extend([Spacer(1,5),HRFlowable(width='100%',thickness=1,color=colors.HexColor('#98ABB9'))])
 elif l.startswith('## '):
  if l=='## Professional Experience':story += [PageBreak(),para('Jason Duran Dutton','name'),para('Professional Experience & Research Portfolio','header'),HRFlowable(width='100%',thickness=1,color=colors.HexColor('#98ABB9'))]
  story.append(para(l[3:].upper(),'section'))
 elif l.startswith('- '):story.append(para('• '+l[2:],'bullet'))
 elif l.startswith('**'):story.append(para(l.strip(),'job'))
 else:story.append(para(l))
def page(canvas,doc):
 canvas.setFont('Body',8);canvas.setFillColor(muted)
 canvas.drawString(42,23,'Jason Duran Dutton | Master résumé')
 canvas.drawRightString(570,23,str(doc.page))
p=ROOT.parent/'Master Resume.pdf'
SimpleDocTemplate(str(p),pagesize=letter,leftMargin=42,rightMargin=42,topMargin=35,bottomMargin=37,title='Jason Duran Dutton | Master Resume',author='Jason Duran Dutton').build(story,onFirstPage=page,onLaterPages=page)
