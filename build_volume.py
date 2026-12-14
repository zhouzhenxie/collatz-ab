"""Build and check the nine-paper edition in the build directory."""
from pathlib import Path
from collections import Counter
import subprocess as sp
import json

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import Fit
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'build'
OUT.mkdir(exist_ok=True)
TMP = OUT / 'book'
TMP.mkdir(exist_ok=True)
DEST = OUT / 'Collatz-AB-nine-papers.pdf'
COVER = TMP / 'contents.pdf'
TITLES = [
    'Additive uniqueness on expanding affine paths',
    'A finite search for the longest initial runs',
    'Branching and overlaps in carry arrays',
    'Initial heights, repeated factors and switch positions',
    'Repeated digit factors in several bases',
    'Perfect powers on Collatz paths',
    'Multiplicative rank and trajectory height',
    'Sparse combinations and constant translation sums',
    'Periodic extensions and gaps in Hankel orders',
]
LENGTHS = [27, 6, 52, 27, 12, 10, 18, 37, 12]
IDS = ['P%02d' % j for j in range(1,10)]
PATHS = [(ROOT / 'papers') / pid / (pid + '.pdf') for pid in IDS]
STARTS = [1 + sum(LENGTHS[:i]) for i in range(9)]   # Zero-based physical pages.
assert STARTS == [1, 28, 34, 86, 113, 125, 135, 153, 190]
assert sum(LENGTHS) == 201

def cover():
    for face, ttf in [('Serif','NotoSerif-Regular'), ('Sans','NotoSans-Regular'),
                      ('Bold','NotoSans-Bold')]:
        pdfmetrics.registerFont(TTFont(face, '/usr/share/fonts/truetype/noto/' + ttf + '.ttf'))
    c = canvas.Canvas(str(COVER),pagesize=(612,792),invariant=True,pageCompression=1)
    c.setTitle('Contents')
    ink, accent = HexColor('#142F44'), HexColor('#066B65')
    soft, line = HexColor('#415B6A'), HexColor('#CBD7DA')
    left, right = 53, 559

    def text(x,y,s,face='Sans',size=10.5,col=ink,tracking=0,end=559,align='left'):
        width=pdfmetrics.stringWidth(s,face,size) + tracking*(len(s)-1)
        if align=='right':
            x-=width
        elif align=='center':
            x-=width/2
        assert x>=left-0.1 and x+width<=end+0.1,(s,x,width,end)
        t=c.beginText(x,y)
        t.setFillColor(col)
        t.setFont(face,size)
        t.setCharSpace(tracking)
        t.textOut(s)
        t.setCharSpace(0)
        c.drawText(t)

    def rule(y,col=line,weight=.55):
        c.setLineWidth(weight)
        c.setStrokeColor(col)
        c.line(left,y,right,y)

    text(left,740,'NUMBER THEORY','Bold',9,accent,1.45)
    text(right,740,'NINE MANUSCRIPTS','Bold',9,soft,1.45,align='right')
    rule(727,ink,1.0)
    text(left-0.05,661,'Collatz A/B','Serif',44,ink,end=368)
    for y,block,pattern in [(691,'A','OOOOEE'),(662,'B','OOOOOEE')]:
        text(376,y-4,block,'Bold',11,ink)
        for i,letter in enumerate(pattern):
            x=404+24*i
            c.setLineWidth(1.0)
            c.setFillColor(accent if letter=='O' else white)
            c.setStrokeColor(accent)
            c.circle(x,y,9.5,stroke=1,fill=1)
            text(x,y-3.3,letter,'Bold',9.4,white if letter=='O' else accent,align='center')
    text(left,620,'O and E mark odd and even inputs to the shortcut Collatz map. It remains open whether',size=11)
    text(left,603,'a single positive integer can generate an infinite sequence of these two blocks.',size=11)
    text(left,555,'Contents','Serif',21)
    text(right,555,'Select a title to open the manuscript.','Sans',9.5,soft,align='right')
    rule(540,ink,.95)
    rects=[]
    for j,(pid,title,start,count) in enumerate(zip(IDS,TITLES,STARTS,LENGTHS)):
        top=540-j*39
        by=top-24
        text(left,by+0.5,pid,'Bold',10,accent,.3)
        text(103,by,title,'Serif',12.3,ink,end=492)
        text(right,by+0.4,f'{start+1}-{start+count}','Sans',10.5,soft,align='right')
        rule(top-39,ink if j==8 else line,.95 if j==8 else .55)
        rects.append((left,top-39,right,top))
    text(left,166,'Page ranges refer to this volume. Each manuscript keeps its own page numbers.',
         'Sans',9.5,soft)
    text(left,116,'ABOUT THIS EDITION','Bold',9,accent,1.1)
    text(left,94,'P01 and P08 are revised manuscripts. The other seven are drafts.',size=10.6)
    text(left,77,'All nine are AI-assisted. None has undergone independent human peer review.',size=10.6)
    c.showPage()
    c.save()
    return rects

def coords(vals):
    return tuple(round(float(v),4) if isinstance(v,(float,int)) else None for v in vals)

def xyz(dest):
    assert dest.typ=='/XYZ',dest
    return coords((dest.left,dest.top,dest.zoom))

def body(path):
    pages=sp.check_output(['pdftotext','-layout',str(path),'-']).split(b'\f')
    assert pages.pop()==b''
    return pages

def flatten(reader, tree, offset=0, depth=0):
    for ent in tree:
        if isinstance(ent,list):
            yield from flatten(reader,ent,offset,depth+1)
        else:
            page=reader.get_destination_page_number(ent)
            assert 0<=page<len(reader.pages)
            yield (depth,ent.title,offset+page,xyz(ent) if ent.typ=='/XYZ' else str(ent.typ))

def build():
    rects=cover()
    book=PdfWriter()
    book.add_metadata({'/Title':'Collatz A/B | Nine manuscripts',
                       '/Subject':'Two expanding Collatz blocks and related questions in number theory',
                       '/Author':''})
    intro=PdfReader(COVER)
    book.add_page(intro.pages[0])
    book.add_outline_item('Contents',0,bold=True)
    outline=[(0,'Contents',0,'/Fit')]
    links=[]
    expected=[]
    for pid,path,start,n,title,rect in zip(IDS,PATHS,STARTS,LENGTHS,TITLES,rects):
        src=PdfReader(path)
        assert len(src.pages)==n and len(book.pages)==start,(pid,len(src.pages))
        src_text=body(path)
        assert len(src_text)==n
        expected.extend(src_text)
        for page in src.pages:
            assert tuple(page.mediabox)==(0,0,612,792)
            book.add_page(page,excluded_keys=['/Annots'])
        name=pid+'  '+title
        parent=book.add_outline_item(name,start,bold=True,is_open=False)
        outline.append((0,name,start,'/Fit'))
        parents={0:parent}
        for depth,label,where,view in flatten(src,src.outline,start,1):
            assert isinstance(view,tuple)
            parents[depth]=book.add_outline_item(label,where,parent=parents[depth-1],
                                                is_open=False,fit=Fit.xyz(*view))
            outline.append((depth,label,where,view))
        book.add_annotation(0,Link(rect=rect,target_page_index=start))
        links.append((0,coords(rect),'toc',start,('/Fit',)))
        dests=src.named_destinations
        for offset,page in enumerate(src.pages):
            for ref in page.get('/Annots',[]):
                a=ref.get_object()
                assert a['/Subtype']=='/Link'
                action=a['/A']
                box=coords(a['/Rect'])
                if action['/S']=='/URI':
                    url=str(action['/URI'])
                    obj=Link(rect=box,url=url)
                    links.append((start+offset,box,'external',url,None))
                else:
                    assert action['/S']=='/GoTo'
                    target=dests[action['/D']]
                    j=src.get_destination_page_number(target)
                    assert 0<=j<n
                    view=xyz(target)
                    obj=Link(rect=box,target_page_index=start+j,fit=Fit.xyz(*view))
                    links.append((start+offset,box,'internal',start+j,('/XYZ',*view)))
                book.add_annotation(start+offset,obj)
    book.page_mode='/UseOutlines'
    assert len(book.pages)==202
    staging=TMP/'compiled.pdf'
    book.write(str(staging))
    doc=PdfReader(staging)
    assert len(doc.pages)==202
    actual_outline=list(flatten(doc,doc.outline))
    assert actual_outline==outline,[(i,a,b) for i,(a,b) in enumerate(zip(actual_outline,outline)) if a!=b][:4]
    reverse={page.indirect_reference.idnum:i for i,page in enumerate(doc.pages)}
    found=[]
    for i,page in enumerate(doc.pages):
        for ref in page.get('/Annots',[]):
            a=ref.get_object()
            assert a['/Subtype']=='/Link'
            box=coords(a['/Rect'])
            if '/Dest' in a:
                d=a['/Dest']
                target=reverse[d[0].idnum]
                if i:
                    assert any(s<=i<s+n and s<=target<s+n for s,n in zip(STARTS,LENGTHS))
                found.append((i,box,'internal' if i else 'toc',target,(str(d[1]),*coords(d[2:]))))
            else:
                assert a['/A']['/S']=='/URI'
                found.append((i,box,'external',str(a['/A']['/URI']),None))
    assert sorted(links)==sorted(found),list((Counter(links)-Counter(found)).items())[:4]
    assert [a[3] for a in found if a[0]==0]==STARTS
    actual=body(staging)
    cover_text=actual[0].decode()
    assert all(t in cover_text for t in TITLES)
    assert all(f'{s+1}-{s+n}' in cover_text for s,n in zip(STARTS,LENGTHS))
    assert len(actual)==202 and actual[1:]==expected,[j+2 for j,(a,b) in enumerate(zip(actual[1:],expected)) if a!=b]
    stats={'pages':len(actual),'body_pages_exactly_equal':len(expected),
           'bookmarks_original':len(outline)-10,'bookmarks_total':len(outline),
           'verified_links':dict(Counter(a[2] for a in found)),
           'physical_page_starts':[s+1 for s in STARTS]}
    (TMP/'checks.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats,flush=True)
    staging.replace(DEST)

def visual_checks():
    sp.run(['pdftoppm','-png','-r','125','-singlefile','-f','1',str(DEST),str(TMP/'cover')],check=True)
    sp.run(['pdftoppm','-png','-scale-to','286',str(DEST),str(TMP/'p')],check=True)
    # Compare every rendered body page to its source at thumbnail scale.
    for pid,file,start,n in zip(IDS,PATHS,STARTS,LENGTHS):
        sp.run(['pdftoppm','-png','-scale-to','286',str(file),str(TMP/pid)],check=True)
        for j in range(n):
            with Image.open(TMP/f'p-{start+j+1:03d}.png') as a, Image.open(TMP/f'{pid}-{j+1:0{len(str(n))}d}.png') as b:
                assert a.size==b.size and a.tobytes()==b.tobytes(),(pid,j+1)
    def sheet(fname,pages,ncols,scale=1):
        width,height=round(221*scale),round(286*scale)
        dx,dy=width+9,height+22
        im=Image.new('RGB',(ncols*dx+9,dy*((len(pages)+ncols-1)//ncols)+5),'#d9e0e4')
        draw=ImageDraw.Draw(im)
        for j,pno in enumerate(pages):
            x,y=(j%ncols)*dx+9,(j//ncols)*dy+7
            with Image.open(TMP/f'p-{pno:03d}.png') as p:
                im.paste(p.resize((width,height),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+2,y+height+1),str(pno),fill='#142f44')
        im.save(TMP/f'{fname}.png')
    sheet('openings',[s+1 for s in STARTS],3)
    sheet('endings',[s+n for s,n in zip(STARTS,LENGTHS)],3)
    for k in range(3):
        sheet(f'overview-{k+1}',list(range(1+70*k,min(71+70*k,203))),10,.53)
    print('Poppler thumbnail comparison passed for all 201 source pages.')

if __name__=='__main__':
    build()
    visual_checks()
