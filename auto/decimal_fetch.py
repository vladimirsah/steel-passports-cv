"""Reproduce the 23 additional first pages. Rotations were assigned manually."""
import sys,subprocess,hashlib,json
import pymupdf
from pathlib import Path
root=Path(__file__).parent/'decimal'
cache=Path(sys.argv[1]).resolve()
sha=json.load(open(root/'hashes.json'))
for k,url in json.load(open(root/'sources.json')).items():
    path=cache/(k+'.pdf')
    if not path.exists():subprocess.run(['curl','-fsSL','--max-time','60',url,'-o',str(path)],check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sha[k]:raise ValueError(k)
    with pymupdf.open(path) as doc:
        page=doc[0]
        angle=-90 if k in ['7002','7201','7204','7205'] else 90 if k=='7301' else 0
        scale=2350/(page.rect.height if angle else page.rect.width)
        img=cache/(k+'.png')
        page.get_pixmap(matrix=pymupdf.Matrix(scale,scale).prerotate(angle),colorspace=pymupdf.csGRAY).save(img)
    subprocess.run([str(cache/'read'),str(img)],check=True)
