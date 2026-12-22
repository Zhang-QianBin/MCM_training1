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
import zh_a1 as part_a1, zh_a2 as part_a2, zh_b as part_b, zh_c as part_c, zh_memo as memo
from zh_front import titles, summary, overview, disclosure, sources
ROOT=Path(__file__).resolve().parent
FONT=Path(os.environ.get('PAPER_FONTS','C:/Windows/Fonts'))
for family,regular,bold,italic,bolditalic in [
 ('Body','cambria.ttc','cambriab.ttf','cambriai.ttf','cambriaz.ttf'),
 ('Sans','calibri.ttf','calibrib.ttf','calibrii.ttf','calibriz.ttf'),
 ('Title','georgia.ttf','georgiab.ttf','georgiai.ttf','georgiaz.ttf')]:
    for suffix,file in zip(['','B','I','BI'],[regular,bold,italic,bolditalic]):
        fm.registerFont(TTFont(family+suffix,str(FONT/file)))
    fm.registerFontFamily(family,normal=family,bold=family+'B',italic=family+'I',boldItalic=family+'BI')
for cn,font in [('CN','msyh.ttc'),('CNB','msyhbd.ttc'),('Song','simsun.ttc')]:
    fm.registerFont(TTFont(cn,str(FONT/font)))
for cn in ['CN','Song','CNB']:
    fm.registerFontFamily(cn,normal=cn,bold='CNB',italic=cn,boldItalic='CNB')
CJK=re.compile(r'[\u3000-\u303f\u3400-\u9fff\uf900-\ufaff\uff01-\uff65]+')
def chinese(s,f):
    font='CNB' if f.endswith('B') else 'Song' if f=='Body' else 'CN'
    parts=re.split(r'(<[^>]+>)',s)
    bold=False
    for j,q in enumerate(parts):
        if q in ('<b>','</b>'):bold=(q=='<b>')
        if not q.startswith('<'):
            family='CNB' if bold else font
            parts[j]=CJK.sub(lambda m:f'<font name="{family}">{m[0]}</font>',q)
    return ''.join(parts)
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
    if CJK.search(s):f='CNB' if f.endswith('B') else 'CN'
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
    s=re.sub(r'^(表|图) (\d+)\. ',r'<font name="SansB" color="#096B6B">\1 \2.</font>  ',s)
    return s
warn=set()

@lru_cache(maxsize=200000)
def advance(token,font,sz):
    return fm.stringWidth(token,font,sz)
def cn_lines(s,f,size,width):
    # Break at Chinese characters, keeping decimals, identifiers and trailing punctuation together.
    stream=re.findall(r'<[^>]*>|&\w+;|[a-zA-Z0-9_−]+(?:[./,–—:+−-][a-zA-Z0-9_−]+)*%?|.',s)
    runs=[]
    bold=False
    scale=1
    prefix=''
    force=False
    for v in stream:
        if v=='<br/>':
            runs.append([v,-1])
        elif v.startswith('</'):
            if v=='</b>':bold=False
            if v=='</sub>' or v=='</super>':scale=1
            if runs:runs[-1][0]+=v
            else:prefix+=v
        elif v.startswith('<'):
            if v=='<b>':bold=True
            if v.startswith(('<sub ','<super ')):scale=.74
            prefix+=v
        else:
            v2=html.unescape(v)
            ff='CNB' if bold or f.endswith('B') else ('Song' if f=='Body' else 'CN')
            if not CJK.search(v2):ff=f+'B' if bold and f in ('Sans','Body') else f
            adv=advance(v2,ff,size*scale)
            glue=force or (v in '，。、；：？！）】”’…》℃%)],.' or scale<1)
            if glue and runs and runs[-1][1]>=0 and runs[-1][1]+adv<width:
                runs[-1][0]+=prefix+v
                runs[-1][1]+=adv
            else:runs.append([prefix+v,adv])
            force=v in '（【“‘《[('
            prefix=''
    result=[]
    x=0
    for v,adv in runs:
        if adv<0:
            x=0
            result.append(v)
            continue
        if x+adv>width-0.8 and x>0:
            if result and result[-1]==' ':result.pop()
            result.append('<br/>')
            x=0
        if v==' ' and not x:continue
        result.append(v)
        x+=adv
    return ''.join(result)+prefix

def para(s,f,size,lead,fill,w,align=0):
    zh=bool(CJK.search(s))
    if zh:lead=max(lead,size*(1.5 if f=='Body' else 1.28))
    style=ParagraphStyle('p',fontName=f,fontSize=size,leading=lead,textColor=fill,alignment=align,
                         wordWrap=None,allowWidows=1,allowOrphans=1,splitLongWords=1,spaceBefore=0,spaceAfter=0)
    for x in html.unescape(re.sub(r'<[^>]+>','',s)):
        if ord(x)>126 and ord(x) not in fm.getFont('CN' if CJK.search(x) else f).face.charWidths:warn.add((f,x))
    txt=norm(s).replace('<sub>', f'<sub size="{size*.74:.3f}" rise="{size*.23:.3f}">')
    txt=txt.replace('<super>', f'<super size="{size*.74:.3f}" rise="{size*.39:.3f}">')
    if zh:txt=cn_lines(txt,f,size,w)
    p=Paragraph(chinese(txt,f) if zh else txt,style)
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
                size=(9.1 if len(widths)>6 else 9.95)*k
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
def fit(page,top=694,bottom=51,cap=1.15):
    lo,hi=.70,cap
    for _ in range(10):
        k=(lo+hi)/2
        if blocks(page,top,k)>bottom:lo=k
        else:hi=k
    end=blocks(page,top,lo,True)
    print('%2d  text %4.2f  footer gap %4.1f'%(n,11.85*lo,end-37))
    assert end>=bottom-.01
def chrome(num):
    section=next(t for e,t in [(1,'摘要'),(2,'目录'),(3,'研究设计'),(8,'01    数据质量与探索分析'),(11,'02    引用影响力'),(16,'03    前沿模型与开放性'),(21,'04    模型规模与趋势预测'),(23,'05    政策备忘录    /    '+str(num-21)+' / 2'),(24,'参考文献'),(25,'AI 使用披露    /    单独计页')] if num<=e)
    label(X,756,'2027 MCM 集训     /     C 题     /     中文对照稿','SansB',10.5,ink)
    label(X+W,756,section,'SansB',10.5,teal,'r')
    rule(X,747,W,line,.9)
    rule(X,747,54,teal,2.4)
    rule(X,37,W)
    label(X,21,'AI 模型规模、开放性与影响力' if num!=25 else '附页    /    本页不计入解答页数','SansB',9.4,muted)
    label(X+W,21,f'{num:02d}    /    24' if num!=25 else 'AI    /    1','SansB',10,teal,'r')
    if num>1:label(X,711,titles[num-1],'TitleB',22.4,ink,'l',W)
    c.bookmarkPage('p'+str(num))
    c.addOutlineEntry(titles[num-1],'p'+str(num),level=0 if num in [1,2,3,4,9,12,17,22,24,25] else 1)
    if 1<num<25 and num!=2:c.linkRect('Contents','p2',(X,15,X+200,34),relative=0,thickness=0)
def cover():
    label(X,694,'AI 模型规模、开放性与影响力','TitleB',31,ink,'l',W)
    label(X,665,'基于 1,102 个知名模型的增长趋势与数据披露分析','Sans',15.2,teal,'l',W)
    y=draw_p(X,642,summary[0][1],'Body',13.1,16.7,body)
    y-=22
    label(X,y,'各指标有记录的模型数及占比','SansB',10.35,teal)
    for j,(key,val) in enumerate([('参数量',734),('引用次数',624),('训练计算量',546),('训练成本',180)]):
        y-=17.5
        label(X,y,key,'SansB',10.6,ink)
        rect(X+98,y+1,312,6.8,wash)
        rect(X+98,y+1,312*val/1102,6.8,teal if j!=3 else orange)
        label(X+W,y,f'{val:,}    /    {val/1102:.1%}','SansB',10.65,ink,'r')
    rule(X,y-14,W)
    fit(summary[1:],y-27,52,1.14)
def toc():
    entries=[
      ('摘要','主要研究结果与政策建议',1,1),
      ('研究设计','研究对象、证据与分析样本',3,3),
      ('1    数据质量与探索分析','数据核查与字段覆盖率 · 缺失值处理 · 分布与趋势',4,8),
      ('2    引用影响力','完整回归模型 · 模型诊断与变量筛选 · 2015 年后的稳定性',9,11),
      ('3    前沿模型与开放性','模型分类 · 技术特征聚类 · 同等参数规模下的训练计算量',12,16),
      ('4    模型规模与趋势预测','年度中位数 · 预测至 2030 年 · 稠密模型训练词元估计',17,21),
      ('5    致高校的政策备忘录','报告制度、科研评价与算力共享',22,23),
      ('参考文献','数据、统计方法与模型原始文献',24,24),
      ('AI 使用报告','单独计页，不计入解答的页数上限',25,25)]
    y=681
    for title,sub,i,j in entries:
        label(X,y,title,'SansB',14,ink)
        label(X,y-15,sub,'Sans',11.4,muted)
        label(X+W,y,'AI 1' if i==25 else f'{i}–{j}' if i!=j else str(i),'SansB',14,teal,'r')
        rule(X,y-25,W)
        c.linkRect(title,'p'+str(i),(X,y-21,X+W,y+14),relative=0,thickness=0)
        y-=49
    label(X,y-1,'符号与单位','TitleB',15,ink)
    for key,desc in [
        ('P, C','参数总量和训练计算量，后者以浮点运算次数（FLOP）计。'),
        ('O, U, F','权重开放、权重状态未知和题目所给前沿模型标签的指示变量。'),
        ('Y, t','影响力模型中引用次数加一的常用对数和模型发布年份。'),
        ('T, T*','预训练处理的词元总数及稠密模型的估计值 C/(6P)。'),
        ('CI, AP','置信区间与平均精确率。')]:
        y-=22
        label(X,y,key,'SansB',11.9,teal)
        label(X+70,y,desc,'Sans',11.6,body,'l',W-70)
def samples():
    y=draw_p(X,694,overview[0][1],'Body',12.3,15.5)
    y=draw_p(X,y-10,overview[1][1],'Body',12.3,15.5)
    y-=29
    label(X,y,'各项分析分别用了哪些记录？','SansB',15,teal)
    y-=20
    label(X,y,'分析样本','SansB',10.5,muted)
    label(X+W-58,y,'模型数','SansB',10.5,muted,'r')
    label(X+W,y,'占比','SansB',10.5,muted,'r')
    rule(X,y-6,W)
    for key,v in [('全部知名模型',1102),('1990 年及以后发布',1059),('参数量和计算量均有记录',481),('前沿模型分类',401),('共同参数量范围内的样本',335),('引用影响力回归',316),('已核实架构的稠密模型',9)]:
        y-=22
        label(X,y,key,'Sans',11.55,body)
        rect(X+157,y+1,232,7,wash)
        rect(X+157,y+1,232*v/1102,7,teal if v>=401 else color('#427692'))
        label(X+W-58,y,f'{v:,}','SansB',11.6,ink,'r')
        label(X+W,y,f'{v/1102:.1%}','Sans',11.6,ink,'r')
    rule(X,y-9,W)
    y=draw_p(X,y-15,'各条形均以 1,102 个模型为分母。各组样本有重叠。预测时分别使用各项指标的有效观测。','Sans',10.5,12.3,muted)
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
    draw_p(X,695,'全部 62 个字段中有 42 个存在缺失。前两列数值为全样本的缺失数及缺失率，底色深浅表示各时期的缺失率（%），颜色越深，缺失率越高。','Body',11.55,14.1)
    y=653
    rect(X,y-21,W,25,ink)
    label(X+5,y-12,'原始字段名','SansB',10.2,white)
    label(X+187,y-12,'缺失数','SansB',9.8,white,'r')
    label(X+220,y-12,'%','SansB',9.8,white,'r')
    sw=39.4
    for i,b in enumerate(bins):
        xc=X+225+sw*(i+.5)
        label(xc,y-5,b[:4]+'–'+b[-2:],'SansB',9.1,white,'c')
        label(xc,y-15,'n = '+d[('parameters',b)]['group_n'],'Sans',8.85,white,'c')
    for i,g in enumerate(['年代','机构','开放性']):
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
    y=draw_p(X,y-8,'<b>缺失与分组的关联。</b>末三列给出字段缺失标记与发布年代、机构类型及权重开放状态的关联强度，采用 Cramér’s V = √(χ²/n)。各项比较剔除相应分组未知的记录。横线表示缺失标记无变异。V 越接近 1，关联越强。引用缺失与发布年代的关联最强（0.47），参数量缺失与权重开放状态的关联最强（0.38）。','Sans',10.3,11.8,body)
    s='<b>各时期均完整的字段（缺失率为 0%）。</b> '+', '.join(r['field'] for r in rows if not int(r['missing_count']))+'.'
    y=draw_p(X,y-8,s,'Sans',10.1,11.65,body)
    print(' 5  atlas end',round(y))
    assert y>42
def refs():
    y=695
    for ref in sources:
        if isinstance(ref,str):
            y=draw_p(X,y,{'Problem and data':'题目与数据来源','Statistical methods':'统计方法','Primary reports for the dense model sample':'稠密模型样本的原始文献'}[ref],'SansB',13.8,16,teal)-6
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
    c.setTitle('AI 模型规模、开放性与影响力')
    c.setSubject('2027 MCM 集训 C 题中文对照稿，含单独计页的 AI 使用报告')
    pages=part_a1.pages+part_a2.pages+part_b.pages+part_c.pages+memo.pages
    assert len(pages)==20 and len(titles)==25
    for n in range(1,26):
        chrome(n)
        if n==1:cover()
        elif n==2:toc()
        elif n==3:samples()
        elif n==5:atlas()
        elif n==24:refs()
        elif n==25:fit(disclosure,693,56,1.18)
        else:
            page=pages[n-4]
            if n in range(9,22) and page[0][0]=='h':page=page[1:]
            fit(page)
        c.showPage()
    c.save()
    print('Unmapped characters',warn)
    assert not warn
if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'MCM_Problem_C_ZH.pdf')
