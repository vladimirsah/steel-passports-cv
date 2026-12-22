"""Coordinates are expressed on pages uniformly scaled to width 550. No PDF text used at inference."""
import csv,hashlib,json,sys,subprocess
from pathlib import Path
import pymupdf as fitz
from PIL import Image
here=Path(__file__).parent.resolve()
cache=Path(sys.argv[1]).resolve();cache.mkdir(exist_ok=True)
urls=json.loads((here/'urls.json').read_text())
rows=[]
def add(doc,page,x1,x2,hh,records):
    for j,(y,a,b) in enumerate(records):
        for k,(x,v) in enumerate([(x1,a),(x2,b)]):rows.append((doc,page,j,k,x,y,hh,v))
add(0,2,189,220,4.2,[(225.5,430,525),(255.3,400,510)])
add(0,4,185,217,4.2,[(223,370,510)])
for page,records in enumerate([
 [(191,235,335),(197.9,352,479),(204.8,230,335),(211.7,305,455),(218.6,343,473),(225.5,395,495)],
 [(184.1,0,450),(191,0,445)],[(162.4,370,500),(169.3,372,488)],
 [(190,390,510),(196.9,370,490),(203.8,355,465),(210.7,315,460)],
 [(156.5,310,455)],[(169.3,340,455),(176.2,370,500)]]):
    add(2,page+1,520.3,460,3,records)
add(3,1,79.4,148.7,4.1,[(399.4,357,465)])
add(4,1,107.2,245.7,4,[(325.2,320,450),(334.2,320,450)])
add(5,1,242.5,203.5,4.1,[(169.3,425,506),(178.4,450,532)])
add(6,1,520.3,460,3,[(201.6,350,480),(208.5,0,460),(215.4,355,465),(222.2,350,485),(229.1,340,470),(236,0,450),(242.9,0,450),(249.8,0,460)])
add(7,3,452.1,400.2,2.95,[(170.1,310,430),(176.7,370,500)])
out=[];hashes={}
for doc,page in sorted(set(r[:2] for r in rows)):
    pdf=cache/f'{doc}.pdf'
    if not pdf.exists():subprocess.run(['curl','-fLs',urls[str(doc)],'-o',str(pdf)],check=True)
    hashes[doc]=hashlib.sha256(pdf.read_bytes()).hexdigest()
    d=fitz.open(pdf);p=d[page-1]
    for dpi in [72,120,300]:
        pix=p.get_pixmap(dpi=dpi,colorspace=fitz.csGRAY)
        img=Image.frombytes('L',(pix.width,pix.height),pix.samples)
        scale=img.width/550
        current=[r for r in rows if r[:2]==(doc,page)]
        prefix=f'{doc}_{page}_{dpi}'
        files=[cache/(prefix+'.png')]
        img.save(files[0])
        for _,_,j,k,x,y,h,v in current:
            sub=img.crop(tuple(round(a*scale) for a in (x-11,y-h,x+11,y+h)))
            files.append(cache/f'{prefix}_{j}_{k}.png');sub.save(files[-1])
            shift=img.crop(tuple(round(a*scale) for a in (x-11,y-h/2,x+11,y+1.5*h)))
            files.append(cache/f'{prefix}_{j}_{k}_shift.png');shift.save(files[-1])
        missing=[file for file in files if not Path(str(file)+'.json').exists()]
        if missing:subprocess.run([str(here/'reader'),*map(str,missing)],check=True)
        def read(path):return json.loads(Path(str(path)+'.json').read_text())
        full=read(files[0])
        for r,file,shifted in zip(current,files[1::2],files[2::2]):
            _,_,j,k,x,y,h,v=r
            def parse(hits):
                if len(hits)!=1:return 0
                t=hits[0]['text']
                return int(t) if len(t)==3 and t.isascii() and t.isdigit() else 0
            a=parse([hit for hit in full if abs(hit['x']*550-x)<11 and abs(hit['y']*img.height/scale-y)<h])
            b=parse(read(file))
            def feature(path):
                c=Image.open(path).resize((130,48),Image.Resampling.BILINEAR)
                return int(sum(sum(c.crop(box).histogram()[:128]) for box in [(0,0,30,48),(100,0,130,48)])>57)
            out.append([doc,page,j,k,x,y,h,dpi,v,a,b,a if a==b else 0,feature(file),parse(read(shifted)),feature(shifted)])
        print(prefix,flush=True)
with (here/'observations.csv').open('w') as f:
    w=csv.writer(f);w.writerow('doc page row column x y halfheight dpi truth pageOCR crop agreement flag shifted shiftflag'.split());w.writerows(out)
(here/'sources.sha256.json').write_text(json.dumps(hashes,indent=2))
