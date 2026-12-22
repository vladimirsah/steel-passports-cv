import sys,json,subprocess,hashlib
from pathlib import Path
import pymupdf as fitz
root=Path(__file__).resolve().parent / (sys.argv[2] if len(sys.argv)>2 else '.')
cache=Path(sys.argv[1]).resolve();cache.mkdir(exist_ok=True)
for k,url in json.loads((root/'sources.json').read_text()).items():
    path=cache/(k+'.pdf')
    if not path.exists():subprocess.run(['curl','-fsSL','--max-time','60',url,'-o',str(path)],check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=json.loads((root/'hashes.json').read_text())[k]:
        raise ValueError(f'PDF {k} differs from the original')
    doc=fitz.open(path)
    p=doc[0];scale=2350/p.rect.width
    im=cache/(k+'.png')
    if not im.exists():p.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csGRAY).save(im)
    if not Path(str(im)+'.json').exists():subprocess.run([str(cache/'read'),str(im)],check=True)
    print(k,flush=True)
