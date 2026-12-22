"""Supply directory of numbered PDFs and list of file:page:rotation triples."""
import sys,json,time,subprocess,hashlib,pymupdf
from pathlib import Path
from identity import evaluate
def run(p,spec):
    if not (p/'read').exists():
        subprocess.run(['clang','-fobjc-arc','-framework','AppKit','-framework','Vision',str(Path(__file__).with_name('read.m')),'-o',str(p/'read')],check=True)
    for a in spec:
        f,n,r=a.split(':')
        k=f+'-'+n
        dest=p/(k+'.v4')
        if dest.exists():raise FileExistsError(k)
        with pymupdf.open(p/(f+'.pdf')) as pdf:
            q=pdf[int(n)-1]
            s=2350/(q.rect.height if int(r)%180 else q.rect.width)
            img=p/(k+'.png')
            q.get_pixmap(matrix=pymupdf.Matrix(s,s).prerotate(int(r)),colorspace=pymupdf.csGRAY).save(img)
        dest.write_text(json.dumps(evaluate(img,p/'read'),ensure_ascii=False))
        with open(p/'sealed','a') as z:print(k,r,hashlib.sha256(dest.read_bytes()).hexdigest(),int(time.time()),file=z)
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2:])
