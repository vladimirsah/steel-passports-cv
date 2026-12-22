"""Re-run the 41 selected pages with macOS Vision in a private scratch directory."""
from pathlib import Path
import tempfile,hashlib,subprocess,json,argparse
import pymupdf as m
from PIL import Image
import address,address2
base=Path(__file__).parent
b=base/'blind'
def load(s):return json.load(open(b/(s+'.json')))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path,help='Numbered PDF files listed in blind/sources.json')
    directory=parser.parse_args().directory
    for i,(_,h) in load('sources').items():
        if hashlib.sha256((directory/(i+'.pdf')).read_bytes()).hexdigest()!=h:raise ValueError(i)
    mismatch=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp);reader=path/'read'
        subprocess.run(['clang','-fobjc-arc','-framework','AppKit','-framework','Vision',str(base/'read.m'),'-o',str(reader)],check=True)
        for group,logs,variants in [('first','sealed',['first','tuned']),('second','sealed2',['second'])]:
            turns={k:int(r) for k,r,h in (s.split() for s in (b/logs).read_text().splitlines())}
            for k in load(group):
                f,n=k.split('-')
                with m.open(directory/(f+'.pdf')) as doc:
                    q=doc[int(n)-1];r=turns[k];s=2350/(q.rect.height if r else q.rect.width)
                    img=path/(k+'.png')
                    q.get_pixmap(matrix=m.Matrix(s,s).prerotate(r),colorspace=m.csGRAY).save(img)
                subprocess.run([str(reader),str(img)],check=True)
                hits=json.load(open(str(img)+'.json'))
                for v in variants:
                    detector=address if v=='first' else address2
                    method,obs=detector.observations(Image.open(img).convert('L'),hits)
                    if [method,obs]!=load(v)[k][:2]:mismatch.append((v,k))
    print('Changed predictions:',mismatch)
    if mismatch:raise SystemExit(1)
if __name__=='__main__':main()
