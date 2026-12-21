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
import sections as ed
from sections import sections
import argparse
ROOT=Path(__file__).resolve().parent
FONT=Path(os.environ.get('PAPER_FONTS','C:/Windows/Fonts'))
for family,regular,bold,italic,bolditalic in [
 ('Body','times.ttf','timesbd.ttf','timesi.ttf','timesbi.ttf'),
 ('Sans','times.ttf','timesbd.ttf','timesi.ttf','timesbi.ttf'),
 ('Title','times.ttf','timesbd.ttf','timesi.ttf','timesbi.ttf')]:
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
PW,PH=595.27559,841.88976
X=57.7
W=PW-2*X
ink=color('#142E43')
body=color('#182C3B')
teal=color('#000000')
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
    s=re.sub(r'^(Table|Figure|表|图) (\d+)\. ',r'<font name="SansB" color="#000000">\1 \2.</font>  ',s)
    return s
ink=muted=teal=body=colors.black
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
    if zh:lead=max(lead,size*(1.34 if f=='Body' else 1.20))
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

# Source IDs are stable through editing. Readers see references in order of first citation.
order=[1,4,3,5,2,6,9,7,8,10,11,12,14,13]
torder=['1','2','3','4','5','6','7','8a','8','9','10','10a','11','12','13','14','15']
def display(v):
    if isinstance(v,(tuple,list)):return type(v)(display(i) for i in v)
    if not isinstance(v,str):return v
    s=v
    if s=="Indicator":s="Field"
    if s=="OR open":s="Open OR"
    if s=="OR industry-only":s="Industry OR"
    if s=="年份中位数（缺失/观测）":s="中位年份（缺失/观测）"
    for a,b in [
        ('Section 3(a)','Section 6.1'),('第 3(a) 节','第 6.1 节'),
        ('第 1 节描述','第 4.2 节描述'),('described in Section 1 plus','described in Section 4.2 plus'),('Section 1 ','Section 4 '),('Section 2 ','Section 5 '),
        ('Section 3 identifies','Section 6 identifies'),('Section 4 projects','Section 7 projects'),('Section 4 identifies','Section 7 identifies'),
        ('High confidence','Exclude speculative'),('The high-confidence comparison contains','Excluding speculative estimates leaves'),
        ('高可信度对照包含','排除推测性估计后剩下'),('高可信度','排除推测性估计'),
        ('Outside overlap means the ratio lies beyond the groups’ shared scale range.', '“Outside overlap” marks a parameter count beyond the shared range.'),
        ('超出重叠范围表示比值位于','超出重叠范围表示所比较的参数量位于'),
        ('the supplied catalog [R1] with a recorded value','the catalog [R1] with a recorded value'),
        ('[R1, R9]', '[R1] [R9]'),('[R2]', '[R2], pp. 76–77'),
        ('[R2], pp. 76–77].','[R2], pp. 76–77.'),
        ('B5','Figure 13'),('The descriptions of requests here are paraphrases.', 'AI also helped restore the more detailed classification, clustering and matched comparisons, and adapt the report to the ShuWei Cup format. The descriptions of requests here are paraphrases.'),('AI 还协助翻译并排版了这份中文对照稿。','AI 还协助恢复第三问的分类、聚类及匹配比较细节，并按数维杯要求排版和翻译本对照稿。'),
        ('Problem interpretation and division of work','Problem Interpretation and Division of Work'),('Model development and code','Model Development and Code'),('Review of team contributions','Review of Team Contributions'),('Writing and production','Writing and Production'),('Scope of verification','Scope of Verification'),
        ('<b>Keywords</b>','<b><i>Keywords</i></b>'),
        ('·','  /  '),
    ]:s=s.replace(a,b)
    s=s.replace('We choose K by the mean silhouette','We choose K by the mean silhouette score').replace('the 95th percentile of chi-squared','the 95th percentile of a chi-square distribution').replace('Sensitivity to missing-data treatment. OOM denotes orders of magnitude. Logs use base 10.','Missing-data sensitivity. OOM denotes orders of magnitude. Logs use base 10.').replace('High-confidence','Non-speculative')
    if s.startswith(('1. Monitor','2. Make','3. Evaluate','4. Expand')):
        s={'1. Monitor':'1. Monitor Scale and Adjust Compute Budgets','2. Make':'2. Require Transparent Reporting for Funded Projects','3. Evaluate':'3. Assess Openness, Frontier Status and Impact Separately','4. Expand':'4. Expand Academic and Regional Participation'}[s[:s.find(' ',3)]]
    s=re.sub(r'\[R(\d+)\]',lambda m:'['+str(order.index(int(m[1]))+1)+']',s)
    s=re.sub(r'(Table |(?<!代)表 )([1-9]\d*a?)',lambda m:m[1]+str(torder.index(m[2])+1),s)
    s=re.sub(r'; ([a-z])',lambda m:'. '+m[1].upper(),s)
    return s.replace('；','。')
def txt(s):return s[1] if ZH else s[0]
def flow(page,y,k=1,paint=False):
    gap=5.8*k*k
    lead=(14.5 if not ZH else 16.3)+(k-1)*3.1
    def put(s,f,sz,lh,pos=y,width=W,x=X,align=0):
        obj,h=para(s,f,sz,lh,ink,width,align)
        if paint:obj.drawOn(c,x,pos-h)
        return pos-h
    for idx,a in enumerate(page):
        typ=a[0]
        if idx:y-=gap*(1.4 if typ in ('section','head','h') else 1)
        if typ in ('section','head','h'):
            sz=16 if typ=='section' else 14 if typ=='head' else 12.5
            y=put(a[1],'BodyB',sz,sz*1.16,y)
        elif typ in ('p','lead','note'):
            y=put(a[1],'Body',12,lead,y,align=0 if ZH or typ=='note' or '<br/>' in a[1] else 4)
        elif typ=='eq':
            y=put(a[1],'Body',12,16.0,y,align=1)
        elif typ=='key':
            if paint:rule(X,y,W,ink,.8)
            for sym,en,zh in a[1]:
                y-=3*k
                if paint:label(X+4,y-11,sym,'BodyI',12)
                y=put(zh if ZH else en,'Body',12,lead,y,W-64,X+62)
                y-=3*k
            if paint:rule(X,y,W,ink,.8)
        elif typ in ('fig','beside'):
            v=a if typ=='fig' else a[1]
            file=str(ROOT/'figures'/v[1])
            aspect_r=aspect(file)
            if typ=='beside':
                w=232
                h=w/aspect_r
                if paint:c.drawImage(ImageReader(file),X,y-h,width=w,height=h,mask='auto')
                cap=put(v[3],'Body',12,13.6,y-h-2,w,X,1)
                rhs=put(a[2],'Body',12,lead,y-3,W-w-13,X+w+13,0)
                y=min(cap,rhs)
            else:
                bound={'fig3_domain_org_distribution.png':151,'fig5_open_vs_closed_comparison.png':139,'q3b_scale.png':158,'q3b_sensitivity.png':182,'q4a_final_forecast.png':265}.get(v[1],v[2])
                h=min(W/aspect_r,bound*k)
                w=h*aspect_r
                if paint:c.drawImage(ImageReader(file),X+(W-w)/2,y-h,width=w,height=h,mask='auto')
                y-=h+2.2
                y=put(v[3],'Body',12,13.6,y,align=1)
        elif typ=='table':
            y=put(a[3],'Body',12,13.6,y,align=1)-3.4
            widths=[W*t/sum(a[1]) for t in a[1]]
            size=12
            if n==4 and len(a[2])==5:
                widths=[W*t for t in (.185,.077,.165,.161,.090,.111,.107,.104)]
                size=12
            if n==4 and len(a[2])==4:widths=[W*t for t in (.12,.10,.15,.115,.118,.135,.113,.149)]
            if paint:rule(X,y,W,ink,.95)
            for j,row in enumerate(a[2]):
                assert len(row)==len(widths)
                items=[]
                for col,(w,v) in enumerate(zip(widths,row)):
                    items.append(para(v,'SansB' if j==0 else 'Sans',size,size*1.11,ink,w-4,0 if col==0 else 1))
                rh=max(h for p,h in items)+3.7*k
                if paint:
                    x=X
                    for z,(w,(p,h)) in enumerate(zip(widths,items)):
                        p.drawOn(c,x+2,y-(rh+h)/2+.18)
                        x+=w
                y-=rh
                if paint and not j:rule(X,y,W,ink,.52)
            if paint:rule(X,y,W,ink,.9)
        else:raise ValueError(a)
    return y
def fit(page,top=772,bottom=60,limit=1.42):
    page=display(page)
    lo,hi=.73,limit
    for _ in range(9):
        k=(lo+hi)/2
        if flow(page,top,k)>bottom:lo=k
        else:hi=k
    end=flow(page,top,lo,True)
    print(f'{n:2d}  k={lo:.2f}  end={end:.1f}',flush=True)
    if end<bottom-1:overflow.append((n,int(bottom-end)))
def chrome():
    if n!=1:
        if control:label(X,PH-45.5,('队号 ' if ZH else 'Team ')+control,'Body',12)
        label(X+W,PH-45.5,('第 '+str(n)+' 页 / 共 25 页' if ZH else f'Page {n} of 25') if n<=25 else ('附录   AI  /  1' if ZH else 'Appendix   AI  /  1'),'Body',12,ink,'r')
        rule(X,PH-53,W,ink,.72)
        if n!=2:c.linkRect('Contents','pg2',(X,PH-52,X+W,PH-29),thickness=0)
    c.bookmarkPage('pg'+str(n))
    name=next((s[1+ZH] for s in sections if s[0]==n),None)
    names={10:txt(('5.4 Citation Limits and 6. Frontier Models','5.4 引用局限与第 6 节前沿模型')),1:txt(('Summary','摘要')),2:txt(('Contents','目录')),24:txt(('Memorandum (Continued)','备忘录（续）'))}
    c.addOutlineEntry(names.get(n,name),'pg'+str(n),level=0 if n in (1,2,3,4,7,10,18,23,25,26) else 1)
def summary(pg):
    for pos,title,val in [(X+W/6,txt(('Problem Chosen','选题')),''),(X+5*W/6,txt(('Team Control Number','队伍编号')),control)]:
        label(pos,PH-60,title,'BodyB',12,ink,'c',W/3)
        if val:
            label(pos,PH-81,val,'BodyB',16,color('#B70000'),'c',W/3)
        else:
            rule(pos-38,PH-79,76,color('#89919A'),.5)
    label(PW/2,PH-72,'2026 MCM training','BodyB',16,ink,'c',W/3+8)
    rule(X,PH-93,W,ink,1.05)
    label(PW/2,PH-124,txt(('AI Scale, Access and Influence','AI 模型规模、开放性与影响力')),'TitleB',19.5,ink,'c',W)
    label(PW/2,PH-151,txt(('Summary','摘要')),'TitleB',16,ink,'c')
    fit(pg,PH-166,bottom=65,limit=1.68)
def contents():
    label(PW/2,PH-91,txt(('Contents','目录')),'TitleB',18,ink,'c')
    y=PH-125
    for pg,en,cn in sections:
        sub=bool(re.match(r'\d+\.\d',en))
        s=cn if ZH else en
        ft=('CN' if sub else 'CNB') if ZH else ('Body' if sub else 'BodyB')
        x=X+19*sub
        sz=12 if sub else 12.4
        if not sub:y-=3
        label(x,y,s,ft,sz,ink,limit=W-70)
        lab=str(pg) if pg<26 else 'AI'
        label(X+W,y,lab,'BodyB' if not sub else 'Body',12,ink,'r')
        dots=x+fm.stringWidth(s,ft,sz)+5
        count=int((X+W-24-dots)/6.0)
        if count>0:label(dots,y,'. '*count,'Body',12,ink)
        c.linkRect(s,'pg'+str(pg),(x-2,y-4,X+W,y+13),thickness=0)
        y-=19.25
    print('TOC ends',int(y+20))
def refs():
    from front import sources
    paper={s[0]:s for s in sources if isinstance(s,tuple)}
    texts={1:'Epoch AI, <i>Notable Machine Learning Models</i>, 1,102-model snapshot and data dictionary supplied with <i>2027 MCM Training Model 2, Problem C</i>, 1950–2026.',
        2:'D. B. Rubin, <i>Multiple Imputation for Nonresponse in Surveys</i>, New York: Wiley, 1987.',
        3:'J. G. MacKinnon and H. White, Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties, <i>Journal of Econometrics</i>, 29(3): 305–325, 1985.',
        4:'R. Koenker, A note on studentizing a test for heteroscedasticity, <i>Journal of Econometrics</i>, 17(1): 107–112, 1981.',
        5:'R. Tibshirani, Regression shrinkage and selection via the lasso, <i>Journal of the Royal Statistical Society, Series B</i>, 58(1): 267–288, 1996.',
        6:'P. J. Rousseeuw, Silhouettes: A graphical aid to the interpretation and validation of cluster analysis, <i>Journal of Computational and Applied Mathematics</i>, 20: 53–65, 1987.'}
    label(X,756,txt(('References','参考文献')),'BodyB',16)
    y=737
    for i,key in enumerate(order,1):
        s,url=paper[key][1:]
        if key in texts:
            s=texts[key]
            if url:s=f'<link href="{url}">'+s+'</link>'
        else:
            s=re.sub(r' \((\d+)\)\.',r' (\1),',s)
            s+=f' <link href="{url}">{url}</link>, accessed December 21, 2026.'
        label(X,y-11,f'[{i}]','Body',12)
        y=draw_p(X+27,y,s,'Body',12,14.5,body,W-27)-10.2
    label(X,y-16,txt(('Supporting Materials','支撑材料')),'BodyB',14)
    y=draw_p(X,y-24,txt(('The computational appendix is supplied as a separate archive. The program files in <i>support/python/</i> implement all five analyses. The README lists the two Python environments and commands in execution order. The archive also contains the full field audit, validation results and dense-model evidence.','计算附录单独打包。support/python/ 存放五问的完整程序。README 依运行顺序列出两套 Python 环境及命令，压缩包还包含完整字段核查表、验证结果与稠密模型证据。')),'Body',12,15)
    print('References end',round(y))
    if y<49:overflow.append((25,int(50-y)))
def make(folder,lang,id_number):
    global c,n,ZH,control,overflow
    ZH=lang=='zh'
    control=id_number
    overflow=[]
    filename=((control or '2026_MCM_training')+('_ZH' if ZH else '')+'.pdf')
    pages=ed.page_text(ZH)
    dest=folder/filename
    os.environ['SOURCE_DATE_EPOCH']='1797846776'
    c=canvas.Canvas(str(dest),pagesize=(PW,PH),pageCompression=1,invariant=1)
    c.setAuthor('')
    c.setCreator('2026 MCM training')
    c.setTitle(txt(('AI Scale, Access and Influence','AI 模型规模、开放性与影响力')))
    for n in range(1,27):
        chrome()
        if n==1:summary(pages[n])
        elif n==2:contents()
        elif n==25:refs()
        elif n==26:fit([('section',sections[-1][1+ZH])]+pages[26],limit=1.62)
        else:fit(pages[n])
        c.showPage()
    c.save()
    print('Review',overflow,'glyphs',warn)
    assert not overflow and not warn
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--team',default='')
    parser.add_argument('--zh',action='store_true')
    parser.add_argument('--output',type=Path,default=Path.cwd())
    args=parser.parse_args()
    if args.team and not re.fullmatch('[a-zA-Z0-9_-]{1,24}',args.team):raise ValueError('Invalid team number.')
    args.output.mkdir(exist_ok=True,parents=True)
    make(args.output,'zh' if args.zh else 'en',args.team)
