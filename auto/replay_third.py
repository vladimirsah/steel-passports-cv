"""macOS, Vision, PyMuPDF and Pillow. Provide directory containing <source id>.pdf."""
from pathlib import Path
import tempfile,hashlib,subprocess,sys,json,pymupdf
from address3 import run
root=Path(__file__).resolve().parent
b=root/'third'
src=json.loads((b/'sources.json').read_text())
ref=json.loads((b/'out.json').read_text())
rot={k:int(r) for k,r,h,t in (s.split() for s in (b/'sealed').read_text().splitlines())}
with tempfile.TemporaryDirectory() as tmp:
    reader=Path(tmp)/'read'
    subprocess.run(['clang','-fobjc-arc','-framework','AppKit','-framework','Vision',str(root/'read.m'),'-o',str(reader)],check=True)
    for f,(_,sha) in src.items():
        p=Path(sys.argv[1])/(f+'.pdf')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
        with pymupdf.open(p) as d:
            for k in ref:
                if not k.startswith(f+'-'):continue
                q=d[int(k.split('-')[1])-1]
                s=2350/(q.rect.height if rot[k] else q.rect.width)
                im=Path(tmp)/(k+'.png')
                q.get_pixmap(matrix=pymupdf.Matrix(s,s).prerotate(rot[k]),colorspace=pymupdf.csGRAY).save(im)
                assert run(im,reader)==ref[k],k
                print(k,'OK',flush=True)
