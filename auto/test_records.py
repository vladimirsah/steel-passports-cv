"""Replay saved OCR or regenerate it with --pdf DIR --reader PATH (macOS)."""
import argparse,json,hashlib,subprocess,tempfile
from pathlib import Path
from protocol import mill,fill,extract,retry
root=Path(__file__).parent/'fraction'
def evaluate(pdf=None,reader=None):
    saved=json.load(open(root/'records.json')) if not pdf else {}
    sources=json.load(open(root/'sources.json'))
    results={}
    with tempfile.TemporaryDirectory() as work:
        for i,pages in [('17',range(106,121)),('16',[67]),('40',[81,86,87]),('44',[110])]:
            if pdf:
                import pymupdf as m
                from PIL import Image
                f=Path(pdf)/(i+'.pdf')
                assert hashlib.sha256(f.read_bytes()).hexdigest()==sources[i][1]
                doc=m.open(f)
            for n in pages:
                def read(width=2350,box=None):
                    key=f'{i}-{n}-{width}-{box}'
                    if pdf:
                        page=doc[n-1];s=width/(page.rect.height if i=='17' else page.rect.width)
                        path=Path(work)/'tmp.png'
                        page.get_pixmap(matrix=m.Matrix(s,s).prerotate(90 if i=='17' else 0),colorspace=m.csGRAY).save(path)
                        if box:
                            l,t,r,b=box
                            Image.open(path).crop(box).resize((4*(r-l),4*(b-t))).save(path)
                        subprocess.run([reader,str(path)],check=True)
                        saved[key]=[Image.open(path).size,json.load(open(str(path)+'.json'))]
                    return saved[key]
                (w,h),hits=read()
                if i in ('40','44'):
                    unit,rows,crops=mill(hits)
                else:
                    unit='MPa';rows=extract(hits,w,h);crops=[]
                before=[r[:] for r in rows]
                for index,box in crops:fill(rows,index,read(box=box)[1])
                if any(None in r for r in rows):
                    hits=read(3525)[1]
                    if i in ('40','44'):
                        newunit,new,_=mill(hits)
                        if newunit==unit:retry(rows,new)
                    else:retry(rows,extract(hits,w,h))
                results[str(n) if i!='44' else 'copy']=[unit,before,rows]
    if pdf:(root/'records.json').write_text(json.dumps(saved,ensure_ascii=False))
    return results
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--pdf');a.add_argument('--reader')
    print(json.dumps(evaluate(**vars(a.parse_args())),indent=2))
