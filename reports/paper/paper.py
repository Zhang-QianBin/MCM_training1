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
        elif v.startswith('</') or v=='<onDraw name="rad_end"/>':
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
            glue=force or (v in '，。、；：？！）】”’…》℃%)],.*' or scale<1)
            if glue and runs and runs[-1][1]>=0 and runs[-1][1]+adv<width:
                runs[-1][0]+=prefix+v
                runs[-1][1]+=adv
            else:runs.append([prefix+v,adv])
            force=v in '（【“‘《[(√'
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

_rad_state=[None]
def _rad_x(info):
    tx,cur_x=info['tx'],info['cur_x']
    ws=getattr(tx,'_wordSpace',0) or 0
    if not ws:return cur_x
    spaces=0
    for op in reversed(tx._code):
        if op.endswith((' Td',' Tm',' T*')):break
        for m in re.finditer(r'\((.*?)\)\s*Tj',op):spaces+=m.group(1).count(' ')
    return cur_x+spaces*ws
def _rad_start(canv,kind,label):
    info=canv._curr_tx_info
    sz,tall=label.split('|')
    _rad_state[0]=(_rad_x(info),info['cur_y'],float(sz),int(tall))
def _rad_end(canv,kind,label):
    if not _rad_state[0]:return
    x0,y0,sz,tall=_rad_state[0]
    _rad_state[0]=None
    x1=_rad_x(canv._curr_tx_info)
    if x1<=x0:return
    w_rad=fm.stringWidth('√','Body',sz)
    left=x0-w_rad
    top=y0+sz*(0.93 if tall else 0.87)
    bot=y0-sz*0.14
    mid_y=y0+sz*0.34
    t_thin,t_thick=sz*0.044,sz*0.092
    xa,ya=left+w_rad*0.05,mid_y-sz*0.04
    xb,yb=left+w_rad*0.25,mid_y+sz*0.04
    xc,yc=left+w_rad*0.48,bot
    xd,yd=x0-w_rad*0.01,top
    canv.saveState()
    canv.setStrokeColorRGB(0,0,0)
    canv.setFillColorRGB(0,0,0)
    canv.setLineCap(1)
    canv.setLineJoin(0)
    canv.setLineWidth(t_thin)
    pm=canv.beginPath()
    pm.moveTo(xa,ya);pm.lineTo(xb,yb);pm.lineTo(xc,yc);pm.lineTo(xd,yd);pm.lineTo(x1+sz*0.06,yd)
    canv.drawPath(pm,stroke=1,fill=0)
    pt=canv.beginPath()
    pt.moveTo(xb-t_thin*0.3,yb-t_thin*0.2);pt.lineTo(xb+t_thick*0.65,yb-t_thin*0.4)
    pt.lineTo(xc+t_thin*0.35,yc+t_thin*0.8);pt.lineTo(xc-t_thin*0.15,yc+t_thin*0.2)
    pt.close()
    canv.drawPath(pt,stroke=0,fill=1)
    canv.restoreState()
def _wrap_rad(expr,size):
    tall=1 if ('<super' in expr or '²' in expr) else 0
    return f'<font color="#FFFFFF">√</font><onDraw name="rad_start" label="{size}|{tall}"/>{expr}<onDraw name="rad_end"/>'

def para(s,f,size,lead,fill,w,align=0):
    zh=bool(CJK.search(s))
    if zh:lead=max(lead,size*(1.34 if f=='Body' else 1.20))
    style=ParagraphStyle('p',fontName=f,fontSize=size,leading=lead,textColor=fill,alignment=align,
                         wordWrap=None,allowWidows=1,allowOrphans=1,splitLongWords=1,spaceBefore=0,spaceAfter=0)
    for x in html.unescape(re.sub(r'<[^>]+>','',s)):
        if ord(x)>126 and ord(x) not in fm.getFont('CN' if CJK.search(x) else f).face.charWidths:warn.add((f,x))
    txt=norm(s).replace('<sub>', f'<sub size="{size*.74:.3f}" rise="{size*.23:.3f}">')
    txt=txt.replace('<super>', f'<super size="{size*.74:.3f}" rise="{size*.39:.3f}">')
    txt=re.sub(r'√\(([^)]+)\)',lambda m:_wrap_rad(m[1],size),txt)
    txt=re.sub(r'√([0-9A-Za-z])',lambda m:_wrap_rad(m[1],size),txt)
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
        ('B5','Figure 13'),
        ('<b>Keywords</b>','<b><i>Keywords</i></b>'),
        ('·','  /  '),
    ]:s=s.replace(a,b)
    s=s.replace('We choose K by the mean silhouette','We choose K by the mean silhouette score').replace('the 95th percentile of chi-squared','the 95th percentile of a chi-square distribution').replace('Sensitivity to missing-data treatment. OOM denotes orders of magnitude. Logs use base 10.','Missing-data sensitivity. OOM denotes orders of magnitude. Logs use base 10.').replace('High-confidence','Non-speculative')
    s=re.sub(r'\[R(\d+)\]',lambda m:'['+str(order.index(int(m[1]))+1)+']',s)
    s=re.sub(r'(Table |(?<!代)表 )([1-9]\d*a?)',lambda m:m[1]+str(torder.index(m[2])+1),s)
    s=re.sub(r'; ([a-z])',lambda m:'. '+m[1].upper(),s)
    return s.replace('；','。')
def txt(s):return s[1] if ZH else s[0]
def research_map(y, paint):
    """Clickable overview. Fan out from the shared data and rejoin at the memo."""
    height, arrow, gutter = 17, 8, 5
    bottom = y - 3 * height - 2 * arrow
    if not paint:
        return bottom
    navy = color('#183A52')
    green = color('#165E62')
    edge = color('#557781')
    pages = {q: entry[0] for entry, q in ed.questions.items()}
    def node(q, caption, x, top, width, fill, text_color):
        name = f'Q{q}   ' + txt(caption)
        font = 'CNB' if ZH else 'BodyB'
        assert fm.stringWidth(name, font, 12) < width - 6, name
        rect(x, top-height, width, height, fill)
        label(x+width/2, top-height/2-4, name, font, 12, text_color, 'c')
        c.linkRect(name, 'pg'+str(pages[q]), (x,top-height,x+width,top), thickness=0)
    def down(x, top):
        c.setLineWidth(1)
        c.setStrokeColor(edge)
        c.line(x,top,x,top-arrow+3)
        head = c.beginPath()
        head.moveTo(x-3, top-arrow+4)
        head.lineTo(x+3, top-arrow+4)
        head.lineTo(x, top-arrow)
        head.close()
        c.setFillColor(edge)
        c.drawPath(head, fill=1, stroke=0)
    node(1, ('Data quality and coverage', '数据质量与覆盖情况'), X, y, W, navy, white)
    middle = y-height-arrow
    side = 122
    parts = [(2, ('Citation impact','引用影响力'), side),
             (3, ('Frontier models and weight access','前沿模型与权重开放'), W-2*(side+gutter)),
             (4, ('Scale forecasts','规模预测'), side)]
    x = X
    for q, title, width in parts:
        down(x+width/2, y-height)
        node(q, title, x, middle, width, color('#E4EFF2'), navy)
        down(x+width/2, middle-height)
        x += width+gutter
    node(5, ('University funding and shared computing', '高校科研资助与算力共享'),
         X, bottom+height, W, green, white)
    return bottom

def missingness_matrix(y,k,paint):
    """Figure 1 is a vector heatmap. Paired fields have identical missing indicators."""
    eras=['1950-1999','2000-2011','2012-2017','2018-2021','2022-2026']
    groups=['era_bin','org_category','is_open_weights']
    fields=[
        ('Hardware use (HFU)','hardware_utilization_hfu'),
        ('Cloud cost','training_compute_cost_cloud_usd'),
        ('Upfront compute cost','training_compute_cost_upfront_usd'),
        ('Hardware use (MFU)','hardware_utilization_mfu'),
        ('Fine-tuning FLOP','finetune_compute_flop'),
        ('Batch size','batch_size'),
        ('Base model','base_model'),
        ('Training cost, 2023 USD','training_compute_cost_2023_usd'),
        ('Training power','training_power_draw_w'),
        ('Active parameters','active_parameters'),
        ('Training hours','training_time_hours'),
        ('Hardware count','hardware_quantity'),
        ('Numerical format','numerical_format'),
        ('Epochs','epochs'),
        ('Inference code access','inference_code_accessibility'),
        ('Hardware purchase cost','hardware_acquisition_cost_usd'),
        ('Training hardware','training_hardware'),
        ('Implied tokens + log','implied_training_tokens','log10_implied_training_tokens'),
        ('Training FLOP + log','training_compute_flop','log10_training_compute_flop'),
        ('Citations','citations'),
        ('Training dataset','training_dataset'),
        ('Dataset size + log','training_dataset_size','log10_training_dataset_size'),
        ('Training code access','training_code_accessibility'),
        ('Parameters + log','parameters','log10_parameters'),
        ('Open weights / flag','open_model_weights','is_open_weights'),
        ('Model access','model_accessibility'),
        ('Estimate confidence','confidence'),
        ('Reference title','reference_title'),
        ('Institution type','organization_type'),
        ('Countries / primary','countries','primary_country'),
        ('Institution / primary','organization','primary_organization'),
        ('Tasks','tasks'),('Link','link'),('Domains / primary','domains','primary_domain')]
    dy=11.50+1.1*(k-1)
    bottom=y-32-dy*len(fields)
    if not paint:return bottom
    with (ROOT/'data'/'table1a_missingness_atlas.csv').open(encoding='utf-8-sig') as f:
        rows={r['field']:r for r in csv.DictReader(f)}
    assert {key for _,*group in fields for key in group}=={x for x,r in rows.items() if int(r['missing_count'])}
    cols=[135,32,37]+[37]*5+[30,31,30]
    assert abs(sum(cols)-W)<.2
    starts=[X+sum(cols[:i]) for i in range(len(cols))]
    def cell(i,z,s,bold=False,tone=ink):
        size=12
        font='BodyB' if bold else 'Body'
        assert fm.stringWidth(s,font,size)<cols[i]-1,(i,s)
        label(starts[i]+(2 if not i else cols[i]/2),z,s,font,size,tone,'c' if i else 'l')
    rule(X,y,W,ink,.9)
    for i,(a,b) in enumerate(zip(['Field','Miss','All','50–99','00–11','12–17','18–21','22–26','Era','Org.','Wt.'],
                                 ['Denominator','n','1102','77','70','198','234','523','1102','1082','848'])):
        cell(i,y-12,a,True)
        cell(i,y-25,b,False,color('#354F60'))
    y-=30
    rule(X,y,W,ink,.6)
    for j,(title,*keys) in enumerate(fields):
        row=rows[keys[0]]
        assert all(list(rows[x].values())[1:]==list(row.values())[1:] for x in keys)
        values=[title,row['missing_count'],f"{float(row['missing_rate_pct']):.2f}"]
        values.extend(f"{float(row[e+'_missing_pct']):.1f}" for e in eras)
        values.extend(row[g+'_v_in_manuscript'] for g in groups)
        if j%2:rect(X,y-dy,W,dy,color('#F1F4F6'))
        for i,v in enumerate(values):
            if 2<=i<=7:
                t=float(v)/100
                rect(starts[i]+.25,y-dy+.2,cols[i]-.5,dy-.4,colors.Color(1-.42*t,1-.21*t,1-.18*t))
            cell(i,y-dy*.79,v)
        y-=dy
    rule(X,y,W,ink,.8)
    return bottom

def flow(page,y,k=1,paint=False,*,spacing=None):
    if spacing is None:
        gap=5.8*k*k
        lead=(14.5 if not ZH else 16.3)+(k-1)*3.1
    else:
        lead,gap=spacing
    def put(s,f,sz,lh,pos=y,width=W,x=X,align=0):
        obj,h=para(s,f,sz,lh,ink,width,align)
        if paint:obj.drawOn(c,x,pos-h)
        return pos-h
    for idx,a in enumerate(page):
        typ=a[0]
        if idx:y-=gap*(1.4 if typ in ('section','head','h') else 1)
        if typ=='roadmap':
            y=research_map(y,paint)
        elif typ=='paired_head':
            if paint:
                label(X,y-15,a[1],'BodyB',16)
                label(X+W,y-15,a[2],'BodyB',13,ink,'r')
            y-=19
        elif typ=='conclusion':
            y-=12
            if paint:rule(X,y,W,color('#265669'),1.05)
            y=put(a[1],'BodyB',16,19.2,y-7)
        elif typ=='signature':
            y=put(a[1],'Body',12,lead,y,align=2)
        elif typ=='atlas':
            y=missingness_matrix(y,k,paint)
        elif typ in ('section','head','h'):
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
                bound={'fig3_domain_org_distribution.png':151,'fig5_open_vs_closed_comparison.png':139,'q3b_scale.png':158,'q3b_sensitivity.png':182,'q4a_final_forecast.png':290}.get(v[1],v[2])
                h=min(W/aspect_r,bound*k)
                w=h*aspect_r
                if paint:c.drawImage(ImageReader(file),X+(W-w)/2,y-h,width=w,height=h,mask='auto')
                y-=h+2.2
                y=put(v[3],'Body',12,13.6,y,align=1)
        elif typ=='table':
            y=put(a[3],'Body',12,13.6,y,align=1)-3.4
            widths=[W*t/sum(a[1]) for t in a[1]]
            size=12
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
        label(X+W,PH-45.5,('第 '+str(n)+' 页 / 共 25 页' if ZH else f'Page {n} of 25') if n<=25 else ('AI 使用报告　1 / 1' if ZH else 'AI   1 / 1'),'Body',12,ink,'r')
        rule(X,PH-53,W,ink,.72)
        if n!=2:c.linkRect('Contents','pg2',(X,PH-52,X+W,PH-29),thickness=0)
    c.bookmarkPage('pg'+str(n))
    name=next((s[1+ZH] for s in sections if s[0]==n),None)
    names={10:txt(('5.4 Selection and 6. Frontier Models','5.4 样本选择与第 6 节前沿模型')),1:txt(('Summary','摘要')),2:txt(('Contents','目录')),24:txt(('Memorandum (Continued)','备忘录（续）'))}
    c.addOutlineEntry(names.get(n,name),'pg'+str(n),level=0 if n in (1,2,3,4,7,10,18,23,25,26) else 1)
def summary(pg):
    for pos,title,val in [(X+W/6,txt(('Problem Chosen','选题')),'C' if control else ''),(X+5*W/6,txt(('Team Control Number','队伍编号')),control)]:
        label(pos,PH-60,title,'BodyB',12,ink,'c',W/3)
        if val:
            label(pos,PH-81,val,'BodyB',16,color('#B70000'),'c',W/3)
        else:
            rule(pos-38,PH-79,76,color('#89919A'),.5)
    label(PW/2,PH-72,'2026 MCM training','BodyB',16,ink,'c',W/3+8)
    rule(X,PH-93,W,ink,1.05)
    label(PW/2,PH-124,txt(('AI Scale, Access and Influence','AI 模型规模、开放性与影响力')),'TitleB',19.5,ink,'c',W)
    label(PW/2,PH-151,txt(('Summary','摘要')),'TitleB',16,ink,'c')
    # Fix spacing on the summary sheet only. Keep all paragraphs at 12 pt.
    leading = 16.4 if ZH else 14.0
    gap = 5.0
    end = flow(display(pg), PH-166, paint=True, spacing=(leading, gap))
    print(f'{n:2d}  lead={leading:.1f}  gap={gap:.1f}  end={end:.1f}',flush=True)
    if end < 65:
        overflow.append((n, round(65-end, 1)))
def contents():
    label(PW/2,PH-91,txt(('Contents','目录')),'TitleB',18,ink,'c')
    y=PH-125
    for pg,en,cn in sections:
        sub=bool(re.match(r'\d+\.\d',en))
        s=cn if ZH else en
        question=ed.questions.get((pg,en,cn))
        if question:
            s+=f'   (Q{question})'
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
        y-=20.5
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
            s=re.sub(r'^([^,]+), (.+?), et al\. \((\d{4})\)\. (.*)\.$',r'\2 \1 et al., \4, <i>arXiv</i>, \3.',s)
            s+=f' <link href="{url}">{url}</link>, accessed December 21, 2026.'
        label(X,y-11,f'[{i}]','Body',12)
        y=draw_p(X+27,y,s,'Body',12,14.5,body,W-27)-10.2
    print('References end',round(y))
    if y<49:overflow.append((25,int(50-y)))
def make(folder,lang,id_number):
    global c,n,ZH,control,overflow
    ZH=lang=='zh'
    control=id_number
    overflow=[]
    filename=((control or '2026_MCM_training')+('_ZH' if ZH else '')+'.pdf')
    pages=ed.page_text(ZH)
    team_label = ('队伍 ' if ZH else 'Team ') + control if control else txt(('Modeling Team','建模团队'))
    for page in (23, 24):
        pages[page] = [tuple(v.replace('{team}', team_label) if isinstance(v, str) else v for v in block) for block in pages[page]]
    dest=folder/filename
    os.environ['SOURCE_DATE_EPOCH']='1797846776'
    c=canvas.Canvas(str(dest),pagesize=(PW,PH),pageCompression=1,invariant=1)
    c._namedCB['rad_start']=_rad_start
    c._namedCB['rad_end']=_rad_end
    c.setAuthor('')
    c.setCreator('2026 MCM training')
    c.setTitle(txt(('AI Scale, Access and Influence','AI 模型规模、开放性与影响力')))
    for n in range(1,27):
        chrome()
        if n==1:summary(pages[n])
        elif n==2:contents()
        elif n==25:refs()
        elif n==26:fit([('section',sections[-1][1+ZH])]+pages[26],limit=1.35)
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
