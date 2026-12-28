"""Lay out the training paper and its translation on facing halves."""
from pathlib import Path
import io,sys
from pypdf import PdfReader,PdfWriter
from pypdf.annotations import Link
from pypdf.generic import Fit
from reportlab.pdfgen.canvas import Canvas
from sections import sections
titles=['摘要','目录']+[next((z for pg,e,z in sections if pg==num),'备忘录（续）') for num in range(3,27)]
titles[9]='5.4 样本选择与第 6 节前沿模型'
def parallel(folder,base):
    paths=[folder/(base+'.pdf'),folder/(base+'_ZH.pdf')]
    readers=[PdfReader(f) for f in paths]
    assert all(len(r.pages)==26 for r in readers)
    doc=PdfWriter()
    doc.add_metadata({'/Title':'AI 模型规模、开放性与影响力 · 中英逐页对照','/Author':'2026 MCM training'})
    links=[]
    rule=io.BytesIO()
    w,h=map(float,(readers[0].pages[0].mediabox.width,readers[0].pages[0].mediabox.height))
    ca=Canvas(rule,pagesize=(2*w,h),invariant=1)
    ca.setStrokeColorRGB(.76,.83,.84)
    ca.setLineWidth(.75)
    ca.line(w,20,w,h-20)
    ca.showPage()
    ca.save()
    rail=PdfReader(rule).pages[0]
    targets=[{p.indirect_reference.idnum:i for i,p in enumerate(r.pages)} for r in readers]
    for j in range(26):
        pair=doc.add_blank_page(width=2*w,height=h)
        for side,r in enumerate(readers):
            p=r.pages[j]
            for ind in p.get('/Annots',[]):
                a=ind.get_object()
                rect=tuple(float(v)+(w*side if k in (0,2) else 0) for k,v in enumerate(a['/Rect']))
                if '/Dest' in a:
                    dest=targets[side][a['/Dest'][0].idnum]
                    links.append((j,Link(rect=rect,target_page_index=dest,fit=Fit.fit())))
                if '/A' in a:
                    links.append((j,Link(rect=rect,url=str(a['/A']['/URI']))))
            if '/Annots' in p:del p['/Annots']
            pair.merge_translated_page(p,w*side,0,expand=False)
        pair.merge_page(rail)
        pair.compress_content_streams()
    for pg,link in links:doc.add_annotation(page_number=pg,annotation=link)
    parent=None
    for i,title in enumerate(titles):
        if i+1 in (1,2,3,4,7,10,18,23,25,26):
            parent=doc.add_outline_item(title=title,page_number=i)
        else:
            doc.add_outline_item(title=title,page_number=i,parent=parent)
    doc.page_layout='/SinglePage'
    doc.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True)
    path=folder/(base+'_Bilingual.pdf')
    doc.write(path)
    print('Bilingual',len(doc.pages),path.stat().st_size,len(links))
if __name__=='__main__':
    parallel(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path.cwd(),sys.argv[2] if len(sys.argv)>2 else '2026_MCM_training')
