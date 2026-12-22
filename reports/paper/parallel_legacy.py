"""Lay out the training paper and its translation on facing halves."""
from pathlib import Path
import io,sys
from pypdf import PdfReader,PdfWriter
from pypdf.annotations import Link
from pypdf.generic import Fit
from reportlab.pdfgen.canvas import Canvas
from zh_front import titles
def parallel(folder):
    paths=[folder/'MCM_Problem_C.pdf', folder/'MCM_Problem_C_ZH.pdf']
    readers=[PdfReader(f) for f in paths]
    assert all(len(r.pages)==25 for r in readers)
    doc=PdfWriter()
    doc.add_metadata({'/Title':'AI 模型规模、开放性与影响力 · 中英逐页对照','/Author':'MCM Training | Problem C'})
    links=[]
    rule=io.BytesIO()
    ca=Canvas(rule,pagesize=(1224,792),invariant=1)
    ca.setStrokeColorRGB(.76,.83,.84)
    ca.setLineWidth(.75)
    ca.line(612,20,612,772)
    ca.showPage()
    ca.save()
    rail=PdfReader(rule).pages[0]
    targets=[{p.indirect_reference.idnum:i for i,p in enumerate(r.pages)} for r in readers]
    for j in range(25):
        pair=doc.add_blank_page(width=1224,height=792)
        for side,r in enumerate(readers):
            p=r.pages[j]
            for ind in p.get('/Annots',[]):
                a=ind.get_object()
                rect=tuple(float(v)+(612*side if k in (0,2) else 0) for k,v in enumerate(a['/Rect']))
                if '/Dest' in a:
                    dest=targets[side][a['/Dest'][0].idnum]
                    links.append((j,Link(rect=rect,target_page_index=dest,fit=Fit.fit())))
                if '/A' in a:
                    links.append((j,Link(rect=rect,url=str(a['/A']['/URI']))))
            if '/Annots' in p:del p['/Annots']
            pair.merge_translated_page(p,612*side,0,expand=False)
        pair.merge_page(rail)
        pair.compress_content_streams()
    for pg,link in links:doc.add_annotation(page_number=pg,annotation=link)
    parent=None
    for i,title in enumerate(titles):
        if i+1 in (1,2,3,4,9,12,17,22,24,25):
            parent=doc.add_outline_item(title,i)
        else:
            doc.add_outline_item(title,i,parent=parent)
    doc.page_layout='/SinglePage'
    doc.compress_identical_objects(remove_duplicates=True,remove_unreferenced=True)
    path=folder/'MCM_Problem_C_Bilingual.pdf'
    doc.write(path)
    print('Bilingual',len(doc.pages),path.stat().st_size,len(links))
if __name__=='__main__':
    parallel(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path.cwd())
