from pathlib import Path
import docx,json,re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as W
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT as V,WD_TABLE_ALIGNMENT as T
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
p=Path("tmp/paper1214")
c=json.loads((p/'content.json').read_text(encoding='utf8'))
paper=Document()
sec=paper.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=Cm(2.35);sec.right_margin=Cm(2.35)
sec.top_margin=Cm(2.18);sec.bottom_margin=Cm(2.12);sec.header_distance=Cm(1.02);sec.footer_distance=Cm(1.08)
sec._sectPr.remove(sec._sectPr.find(qn('w:docGrid'))) if sec._sectPr.find(qn('w:docGrid')) is not None else None
ink='101820';sub='3E5665';nav='214C65';steel='DFE9EE'
def xml(el,tag,**args):
 a=OxmlElement('w:'+tag)
 for k,v in args.items():a.set(qn('w:'+k),str(v))
 el.append(a)
 return a
def font(r,size=11.5,weight=False,col=ink,ea=None,l='Times New Roman'):
 r.font.name=l;r.font.size=Pt(size);r.bold=weight;r.font.color.rgb=RGBColor.from_string(col)
 a=r._element.get_or_add_rPr().rFonts
 for k in ('eastAsiaTheme','asciiTheme','hAnsiTheme','cstheme'):
    a.attrib.pop(qn('w:'+k),None)
 for k,v in [('ascii',l),('hAnsi',l),('eastAsia',ea or ('微软雅黑' if weight else '宋体'))]:
    a.set(qn('w:'+k),v)
 return r
def fmt(a,sp=19,bf=0,af=0,align=W.JUSTIFY,indent=0):
 f=a.paragraph_format
 f.space_before=Pt(bf);f.space_after=Pt(af);f.line_spacing=Pt(sp);f.first_line_indent=Pt(indent)
 f.widow_control=True;a.alignment=align
 props=a._p.get_or_add_pPr()
 xml(props,'snapToGrid',val='0')
 xml(props,'autoSpaceDE',val='0');xml(props,'autoSpaceDN',val='0')
 return a
def field(pg,s):
 el=OxmlElement('w:fldSimple');el.set(qn('w:instr'),s);pg._p.append(el)
for name,size in [('Normal',11.5),('Title',19),('Heading 1',15),('Heading 2',12.5),('Caption',9.5)]:
 style=paper.styles[name];font(style,size,name in ['Title','Heading 1','Heading 2'])
 style.font.italic=False
 for item in style._element.xpath('./w:pPr/w:pBdr'):
    item.getparent().remove(item)
a=fmt(sec.header.paragraphs[0],14,align=W.LEFT)
a.paragraph_format.tab_stops.clear_all()
from docx.enum.text import WD_TAB_ALIGNMENT
a.paragraph_format.tab_stops.add_tab_stop(Cm(16.29),WD_TAB_ALIGNMENT.RIGHT)
font(a.add_run('计算机系统实证研究'),8.5,False,sub,'微软雅黑')
font(a.add_run('\t跨服务凭据更新的顺序与来源核验'),8.5,False,sub)
xml(xml(a._p.get_or_add_pPr(),'pBdr'),'bottom',val='single',sz=5,color='AABDC6',space=5)
a=fmt(sec.footer.paragraphs[0],14,align=W.CENTER);font(a.add_run(''),9,False,sub);field(a,"PAGE")
def par(*args,st='Normal',**kw):
 return fmt(paper.add_paragraph(style=st),*args,**kw)
def cap(s,top=False):
 a=par(14,5,5,W.CENTER if top else W.LEFT,st='Caption');font(a.add_run(s),9.5,False,sub,'宋体')
 a.paragraph_format.keep_with_next=top
def table(key):
 dt=c['tables'][key];cap(dt['head'],True)
 t=paper.add_table(rows=0,cols=len(dt['w']));t.autofit=False;t.alignment=T.CENTER
 for j,w in enumerate(dt['w']):t.columns[j].width=Cm(16.22*w/100)
 prop=t._tbl.tblPr;mar=xml(prop,'tblCellMar')
 for k,v in [('top',48),('bottom',48),('left',75),('right',75)]:xml(mar,k,w=v,type='dxa')
 br=xml(prop,'tblBorders')
 for k in ('top','bottom','insideH'):xml(br,k,val='single',sz=4,color='CCD7DC')
 for i,values in enumerate(dt['rows']):
    row=t.add_row();rr=row._tr.get_or_add_trPr();xml(rr,'cantSplit')
    if i==0:xml(rr,'tblHeader',val='1')
    for j,(cell,w,val) in enumerate(zip(row.cells,dt['w'],values)):
        cell.width=Cm(16.22*w/100);cell.vertical_alignment=V.CENTER
        if i==0 or i%2==0:xml(cell._tc.get_or_add_tcPr(),'shd',fill=steel if i==0 else 'F3F6F7')
        align=W.RIGHT if ((key=='t2' and j in (3,4))or(key=='t1'and j in(1,2)))else (W.CENTER if key=='t2' else W.LEFT)
        a=fmt(cell.paragraphs[0],14,0,0,align)
        font(a.add_run(val),9.6,i==0,nav if not i else ink)
        a.paragraph_format.keep_with_next=i==0
 if dt.get("note"):cap(dt['note'])
def textline(s,pg,ind):
 if s.startswith('#1 ')or s.startswith('#2 '):
    h=s[1]=='1';a=par(25 if h else 21,0 if ind==0 else 7,5 if h else 3,W.LEFT,st='Heading 1' if h else 'Heading 2')
    font(a.add_run(s[3:]),15 if h else 12.4,True)
    a.paragraph_format.keep_with_next=True
 elif s.startswith('# '):
    font(par(32,1,2,W.CENTER,st='Title').add_run(s[2:]),20,True)
 elif s.startswith('## '):
    font(par(21,0,10,W.CENTER).add_run(s[3:]),12.5,False,sub,'微软雅黑')
 elif s.startswith('!'):
    a=par(17,2,4);font(a.add_run(s[1:s.index('　')]),10.5,True)
    font(a.add_run('　'+s[s.index('　')+1:]),10.5)
 elif s.startswith('@'):font(par(18,4,2,W.CENTER).add_run(s[1:]),12.5,True)
 elif s.startswith('%'):
    a=par(13,1,4);font(a.add_run("Abstract  "),10.5,True);font(a.add_run(s[12:]),10.5)
 elif s.startswith('#F '):
    name=s.split()[1];a=par(16,4,1,W.CENTER);a.paragraph_format.line_spacing=1.0
    a.add_run().add_picture(str(p/(name+'.png')),width=Cm(15.9))
    a.paragraph_format.keep_with_next=True;cap(c['captions'][name])
 elif s.startswith('#T '):table(s.split()[1])
 else:
    size=11 if pg==1 else 11.5
    a=par(18 if pg in (1,9) else 19.5,0,4,W.JUSTIFY,size*2)
    for frag in re.split(r'(\[\d+(?:-\d+)?\])',s):
        if not frag:continue
        if frag.startswith('['):font(a.add_run(frag),9,False,nav)
        else:font(a.add_run(frag),size,False,ink)
for pg,page in enumerate(c['pages'],1):
 seg=[x for x in page.splitlines() if x.strip()]
 for j,s in enumerate(seg):
    textline(s,pg,j)
    if j==0 and pg>1:paper.paragraphs[-1].paragraph_format.page_break_before=True
a=par(21,6,4,W.LEFT,st='Heading 1');font(a.add_run('参考文献'),13.5,True)
for i,(title,href)in enumerate(c['refs'],1):
 a=par(12.15,0,2,W.LEFT,-20);a.paragraph_format.left_indent=Pt(20)
 font(a.add_run(f'[{i}] '),9.6,False,nav)
 link=OxmlElement('w:hyperlink');link.set(qn('r:id'),a.part.relate_to(href,RT.HYPERLINK,is_external=True))
 run=font(a.add_run(title),9.6,False,ink)
 link.append(run._r);a._p.append(link)
font(par(13,4,0,W.LEFT).add_run('在线资料检索日期为 2026 年 12 月 14 日。文献标题链接至原文或出版记录。'),9,False,sub)
paper.core_properties.title=c['stem'];paper.core_properties.author='';paper.core_properties.last_modified_by='';paper.core_properties.subject=c['subtitle']
paper.save(p/'review.docx')
print('ok')