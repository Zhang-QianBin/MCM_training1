"""Build the solution PDF from editable text modules, local audit CSVs and final plots."""
from pathlib import Path
import csv, os, re, sys, html
from functools import lru_cache
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.colors import HexColor as color
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader
from PIL import Image
import part_a1, part_a2, part_b, part_c, memo
from front import titles, summary, overview, disclosure, sources
ROOT=Path(__file__).resolve().parent
FONT=Path(os.environ.get('PAPER_FONTS','C:/Windows/Fonts'))
for family,regular,bold,italic,bolditalic in [
 ('Body','cambria.ttc','cambriab.ttf','cambriai.ttf','cambriaz.ttf'),
 ('Sans','calibri.ttf','calibrib.ttf','calibrii.ttf','calibriz.ttf'),
 ('Title','georgia.ttf','georgiab.ttf','georgiai.ttf','georgiaz.ttf')]:
    for suffix,file in zip(['','B','I','BI'],[regular,bold,italic,bolditalic]):
        fm.registerFont(TTFont(family+suffix,str(FONT/file)))
    fm.registerFontFamily(family,normal=family,bold=family+'B',italic=family+'I',boldItalic=family+'BI')
X=49
W=612-2*X
ink=color('#142E43')
body=color('#182C3B')
teal=color('#096B6B')
muted=color('#425E6C')
line=color('#C7D7DB')
wash=color('#EFF5F5')
white=colors.white
orange=color('#A94728')
def label(x,y,s,f='Sans',size=10,fill=ink,align='l',limit=0):
    if limit: size=min(size,size*limit/max(.01,fm.stringWidth(s,f,size)))
    c.setFillColor(fill)
    c.setFont(f,size)
    {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](x,y,s)
def rule(x,y,w,col=line,lw=.55):
    c.setLineWidth(lw)
    c.setStrokeColor(col)
    c.line(x,y,x+w,y)
def rect(x,y,w,h,col):
    c.setFillColor(col)
    c.rect(x,y,w,h,stroke=0,fill=1)
def norm(s):
    s=re.sub(r'&(?!\w+;|#[0-9]+;)','&amp;',s)
    s=re.sub(r'<(?!/?(?:b|i|super|sub|br|font|a|link|strong)\b)','&lt;',s)
    s=re.sub(r'^(Table|Figure) (\d+)\. ',r'<font name="SansB" color="#096B6B">\1 \2.</font>  ',s)
    return s
warn=set()
def para(s,f,size,lead,fill,w,align=0):
    style=ParagraphStyle('p',fontName=f,fontSize=size,leading=lead,textColor=fill,alignment=align,
                         allowWidows=1,allowOrphans=1,splitLongWords=1,spaceBefore=0,spaceAfter=0)
    for x in html.unescape(re.sub(r'<[^>]+>','',s)):
        if ord(x)>126 and ord(x) not in fm.getFont(f).face.charWidths:warn.add((f,x))
    txt=norm(s).replace('<sub>', f'<sub size="{size*.74:.3f}" rise="{size*.23:.3f}">')
    txt=txt.replace('<super>', f'<super size="{size*.74:.3f}" rise="{size*.39:.3f}">')
    p=Paragraph(txt,style)
    return p,p.wrap(w,1000)[1]
def draw_p(x,y,s,f='Body',size=12,lead=15,fill=body,w=W,align=0):
    p,h=para(s,f,size,lead,fill,w,align)
    p.drawOn(c,x,y-h)
    return y-h
@lru_cache(None)
def aspect(file):
    with Image.open(file) as im:return im.width/im.height
def blocks(page,top,k=1,paint=False):
    y=top
    for idx,a in enumerate(page):
        typ=a[0]
        if idx:y-=(12 if typ=='h' else 8.5)*k**1.8
        if typ in ('p','h','eq','lead','note'):
            f,sz,lh,col,pad,align={
              'p':('Body',11.85,14.75,body,0,0),
              'lead':('Body',13.25,16.60,ink,0,0),
              'note':('Sans',10.6,13.25,muted,0,0),
              'h':('SansB',14,16,teal,0,0),
              'eq':('Body',12.1,16.4,ink,6,1)}[typ]
            p,h=para(a[1],f,sz*k,lh*k,col,W-2*pad,align)
            if paint:
                if typ=='eq':
                    rect(X,y-h-2*pad*k,W,h+2*pad*k,wash)
                    rect(X,y-h-2*pad*k,2,h+2*pad*k,teal)
                p.drawOn(c,X+pad,y-h-pad*k)
            y-=h+2*pad*k
            if typ=='h':y+=4*k
        elif typ in ('fig','table'):
            if typ=='fig':
                file=str(ROOT/'figures'/a[1])
                r=aspect(file)
                h=min(W/r, a[2]*k**1.65)
                w=h*r
                y-=h
                if paint:c.drawImage(ImageReader(file),X+(W-w)/2,y,width=w,height=h,mask='auto')
            else:
                widths=[W*s/sum(a[1]) for s in a[1]]
                size=(9.4 if len(widths)>6 else 10.35)*k
                for j,row in enumerate(a[2]):
                    assert len(widths)==len(row)
                    items=[]
                    for col,(w,v) in enumerate(zip(widths,row)):
                        items.append(para(str(v),'SansB' if j==0 else 'Sans',size,size*1.10,
                                          white if j==0 else body,w-6,0 if col==0 else 1))
                    rh=max(i[1] for i in items)+5.1*k
                    y-=rh
                    if paint:
                        if j==0:rect(X,y,W,rh,ink)
                        elif j%2:rect(X,y,W,rh,wash)
                        x=X
                        for z,(w,(p,h)) in enumerate(zip(widths,items)):
                            p.drawOn(c,x+(4 if z==0 else 3),y+(rh-h)/2+.35*k)
                            x+=w
                if paint:rule(X,y,W,teal,.75)
            y-=4*k
            p,h=para(a[-1],'Sans',10.05*k,11.95*k,muted,W)
            if paint:p.drawOn(c,X,y-h)
            y-=h
        else:raise ValueError(a)
    return y
def fit(page,top=694,bottom=51,cap=1.08):
    lo,hi=.70,cap
    for _ in range(14):
        k=(lo+hi)/2
        if blocks(page,top,k)>bottom:lo=k
        else:hi=k
    end=blocks(page,top,lo,True)
    print('%2d  text %4.2f  footer gap %4.1f'%(n,11.85*lo,end-37))
    assert end>=bottom-.01
def chrome(num):
    section=next(t for e,t in [(1,'SUMMARY SHEET'),(2,'CONTENTS'),(3,'STUDY DESIGN'),(8,'01    DATA QUALITY AND EXPLORATION'),(11,'02    CITATION IMPACT'),(16,'03    FRONTIER STATUS AND OPENNESS'),(21,'04    SCALE AND FORECASTS'),(23,'05    POLICY MEMORANDUM    /    '+str(num-21)+' OF 2'),(24,'REFERENCES'),(25,'AI USE    /    SEPARATE REPORT')] if num<=e)
    label(X,756,'2027 MCM TRAINING     /     PROBLEM C','SansB',10.5,ink)
    label(X+W,756,section,'SansB',10.5,teal,'r')
    rule(X,747,W,line,.9)
    rule(X,747,54,teal,2.4)
    rule(X,37,W)
    label(X,21,'AI SCALE, ACCESS AND INFLUENCE' if num!=25 else 'SUPPLEMENT    /    EXCLUDED FROM THE SOLUTION PAGE COUNT','SansB',9.4,muted)
    label(X+W,21,f'{num:02d}    /    24' if num!=25 else 'AI    /    1','SansB',10,teal,'r')
    if num>1:label(X,711,titles[num-1],'TitleB',22.4,ink,'l',W)
    c.bookmarkPage('p'+str(num))
    c.addOutlineEntry(titles[num-1],'p'+str(num),level=0 if num in [1,2,3,4,9,12,17,22,24,25] else 1)
    if 1<num<25 and num!=2:c.linkRect('Contents','p2',(X,15,X+200,34),relative=0,thickness=0)
def cover():
    label(X,694,'AI scale, access and influence','TitleB',31,ink,'l',W)
    label(X,665,'What 1,102 notable models reveal about growth and the limits of disclosure','Sans',15.2,teal,'l',W)
    y=draw_p(X,642,summary[0][1],'Body',13.1,16.7,body)
    y-=22
    label(X,y,'SHARE OF THE CATALOG WITH RECORDED VALUES','SansB',10.35,teal)
    for j,(key,val) in enumerate([('Parameters',734),('Citations',624),('Training compute',546),('Training cost',180)]):
        y-=17.5
        label(X,y,key,'SansB',10.6,ink)
        rect(X+98,y+1,312,6.8,wash)
        rect(X+98,y+1,312*val/1102,6.8,teal if j!=3 else orange)
        label(X+W,y,f'{val:,}    /    {val/1102:.1%}','SansB',10.65,ink,'r')
    rule(X,y-14,W)
    fit(summary[1:],y-27,52,1.09)
def toc():
    entries=[
      ('Summary sheet','Principal results and policy decision',1,1),
      ('Study design','Population, evidence and analysis samples',3,3),
      ('1    Data quality and exploration','Audit and field coverage · Missing data · Distributions and trends',4,8),
      ('2    Citation impact','Full model · Diagnostics and selection · Stability after 2015',9,11),
      ('3    Frontier status and openness','Classification · Clustering · Compute at a common scale',12,16),
      ('4    Scale and forecasts','Annual medians · Forecasts to 2030 · Dense model token estimates',17,21),
      ('5    Memorandum to the university','Reporting, evaluation and access to research computing',22,23),
      ('References','Data, statistical methods and model reports',24,24),
      ('Report on use of AI','Supplement excluded from the solution page count',25,25)]
    y=681
    for title,sub,i,j in entries:
        label(X,y,title,'SansB',14,ink)
        label(X,y-15,sub,'Sans',11.4,muted)
        label(X+W,y,'AI 1' if i==25 else f'{i}–{j}' if i!=j else str(i),'SansB',14,teal,'r')
        rule(X,y-25,W)
        c.linkRect(title,'p'+str(i),(X,y-21,X+W,y+14),relative=0,thickness=0)
        y-=49
    label(X,y-1,'Notation and units','TitleB',15,ink)
    for key,desc in [
        ('P, C','Total parameters and training compute in floating-point operations (FLOP).'),
        ('O, U, F','Indicators for open weights, unknown weight status and the supplied frontier label.'),
        ('Y, t','Base-10 log of citations plus one and calendar year in the influence model.'),
        ('T, T*','Tokens processed during pretraining and the estimate C/(6P) for dense models.'),
        ('CI, AP','Confidence interval and average precision, respectively.')]:
        y-=22
        label(X,y,key,'SansB',11.9,teal)
        label(X+70,y,desc,'Sans',11.6,body,'l',W-70)
def samples():
    y=draw_p(X,694,overview[0][1],'Body',12.3,15.5)
    y=draw_p(X,y-10,overview[1][1],'Body',12.3,15.5)
    y-=29
    label(X,y,'Which records answer each question?','SansB',15,teal)
    y-=20
    label(X,y,'Analysis sample','SansB',10.5,muted)
    label(X+W-58,y,'Models','SansB',10.5,muted,'r')
    label(X+W,y,'Share','SansB',10.5,muted,'r')
    rule(X,y-6,W)
    for key,v in [('All notable models',1102),('Releases from 1990 onward',1059),('Both P and C recorded',481),('Frontier classification',401),('Common parameter range',335),('Citation regression',316),('Verified dense case studies',9)]:
        y-=22
        label(X,y,key,'Sans',11.55,body)
        rect(X+157,y+1,232,7,wash)
        rect(X+157,y+1,232*v/1102,7,teal if v>=401 else color('#427692'))
        label(X+W-58,y,f'{v:,}','SansB',11.6,ink,'r')
        label(X+W,y,f'{v/1102:.1%}','Sans',11.6,ink,'r')
    rule(X,y-9,W)
    y=draw_p(X,y-15,'Each bar uses the 1,102-model catalog as its denominator. The samples overlap. The forecast uses separate available observations for each indicator.','Sans',10.5,12.3,muted)
    fit(overview[2:],y-15,49,1.095)
def atlas():
    def readcsv(s):
        with (ROOT/'data'/s).open('r',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
    rows=readcsv('table1a_missing_summary.csv')
    grouped=readcsv('table1a_missing_by_group.csv')
    by=[r for r in grouped if r['dimension']=='era_bin']
    def association(field,dim):
        # Cramer's V for a binary response. Exclude unknown group labels.
        pairs=[(int(t['group_n']),int(t['missing'])) for t in grouped
               if t['dimension']==dim and t['field']==field and t['group']!='Unknown']
        n=sum(i for i,j in pairs)
        p=sum(j for i,j in pairs)/n
        if p<=0 or p>=1:return '—'
        v=(sum(i*(j/i-p)**2 for i,j in pairs)/(n*p*(1-p)))**.5
        return f'{v:.2f}'
    bins=sorted({r['group'] for r in by})
    d={(r['field'],r['group']):r for r in by}
    missing=[r for r in rows if int(r['missing_count'])]
    assert len(missing)==42 and len(rows)==62 and len(bins)==5
    draw_p(X,695,'Of 62 fields, 42 have missing values. The first two numerical columns use the full catalog. The shaded cells give the percentage missing within each period, with darker cells indicating more missing data.','Body',11.55,14.1)
    y=653
    rect(X,y-21,W,25,ink)
    label(X+5,y-12,'Original field name','SansB',10.2,white)
    label(X+187,y-12,'Missing','SansB',9.8,white,'r')
    label(X+220,y-12,'%','SansB',9.8,white,'r')
    sw=39.4
    for i,b in enumerate(bins):
        xc=X+225+sw*(i+.5)
        label(xc,y-5,b[:4]+'–'+b[-2:],'SansB',9.1,white,'c')
        label(xc,y-15,'n = '+d[('parameters',b)]['group_n'],'Sans',8.85,white,'c')
    for i,g in enumerate(['Era','Org.','Access']):
        label(X+438+i*30,y-5,'V','SansB',9.0,white,'c')
        label(X+438+i*30,y-15,g,'Sans',8.8,white,'c')
    y-=21
    for j,row in enumerate(missing):
        v=row['field']
        assert sum(int(d[(v,b)]['missing']) for b in bins)==int(row['missing_count'])
        y-=11.3
        if j%2==0:rect(X,y,W,11.3,wash)
        label(X+5,y+2.6,v,'SansB' if v in ['parameters','citations','training_compute_flop'] else 'Sans',9.45,ink,'l',145)
        label(X+187,y+2.6,format(int(row['missing_count']),','),'Sans',9.45,ink,'r')
        label(X+220,y+2.6,f"{float(row['missing_rate_pct']):.2f}",'SansB',9.45,ink,'r')
        for i,b in enumerate(bins):
            pct=float(d[(v,b)]['missing_pct'])
            rgb=[(a+(z-a)*pct/100)/255 for a,z in zip((242,248,248),(8,86,96))]
            rect(X+225+sw*i,y,sw-.6,10.9,colors.Color(*rgb))
            label(X+225+sw*(i+.5),y+2.6,f'{pct:.1f}','Sans',9.15,white if pct>=60 else ink,'c')
        for i,dim in enumerate(['era_bin','org_category','is_open_weights']):
            label(X+438+i*30,y+2.6,association(v,dim),'Sans',9.15,ink,'c')
    rule(X,y,W,teal,.8)
    y=draw_p(X,y-8,'<b>Association with missingness.</b> The last three columns show Cramér’s V = √(χ²/n) for each missingness flag against era, institution type and weight access. Each comparison excludes unknown group labels. A dash indicates no variation. Values closer to 1 show stronger association. Era is most informative for citation gaps (0.47), while weight access is more informative for missing parameter counts (0.38).','Sans',10.3,11.8,body)
    s='<b>Complete in every era (0% missing).</b> '+', '.join(r['field'] for r in rows if not int(r['missing_count']))+'.'
    y=draw_p(X,y-8,s,'Sans',10.1,11.65,body)
    print(' 5  atlas end',round(y))
    assert y>42
def refs():
    y=695
    for ref in sources:
        if isinstance(ref,str):
            y=draw_p(X,y,ref,'SansB',13.8,16,teal)-6
            continue
        i,s,url=ref
        label(X,y-11,f'[R{i}]','SansB',11.3,teal)
        if url:
            addr=url.split('/')[-1] if 'arxiv' in url else url.split('doi.org/')[1]
            tag=('arXiv ' if 'arxiv' in url else 'doi ')+addr
            s+=f'  <link href="{url}" color="#096B6B">{tag}</link>'
        y=draw_p(X+37,y,s,'Body',11.45,14.3,body,W-37)-10.8
    print('24  refs end',round(y))
    assert y>43
def build(output):
    global c,n
    os.environ['SOURCE_DATE_EPOCH']='1797827906'  # Freeze PDF metadata at the training edition build time.
    c=canvas.Canvas(str(output),pagesize=(612,792),pageCompression=1,invariant=1)
    c.setCreator('MCM Training | Problem C')
    c.setAuthor('Problem C | MCM Training')
    c.setTitle('AI scale, access and influence')
    c.setSubject('2027 MCM Training, Problem C · 24-page solution and a separate report on AI use')
    pages=part_a1.pages+part_a2.pages+part_b.pages+part_c.pages+memo.pages
    assert len(pages)==20 and len(titles)==25
    for n in range(1,26):
        chrome(n)
        if n==1:cover()
        elif n==2:toc()
        elif n==3:samples()
        elif n==5:atlas()
        elif n==24:refs()
        elif n==25:fit(disclosure,693,56,1.10)
        else:
            page=pages[n-4]
            if n in range(9,22) and page[0][0]=='h':page=page[1:]
            fit(page)
        c.showPage()
    c.save()
    print('Unmapped characters',warn)
    assert not warn
if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'MCM_Problem_C.pdf')
