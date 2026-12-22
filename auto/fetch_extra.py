"""Reproduce the additional scans, including manual orientation before evaluation."""
from pathlib import Path
import json,hashlib,subprocess,sys
from PIL import Image
import pymupdf
root=Path(__file__).parent/'level2'
cache=Path(sys.argv[1]).resolve()
sha=json.loads((root/'hashes.json').read_text())
for k,url in json.loads((root/'sources.json').read_text()).items():
    path=cache/(k+Path(url).suffix)
    if not path.exists():subprocess.run(['curl','-fsSL','--max-time','60',url,'-o',str(path)],check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sha[k]:raise ValueError(k)
    img=cache/(k+'.png')
    if path.suffix=='.pdf':
        with pymupdf.open(path) as doc:
            p=doc[0];scale=2350/p.rect.width
            p.get_pixmap(matrix=pymupdf.Matrix(scale,scale),colorspace=pymupdf.csGRAY).save(img)
    else:
        im=Image.open(path).convert('L')
        if k in ['5002','5003','5004','5005','5008','5009']:im=im.transpose(Image.Transpose.ROTATE_270)
        if k=='5010':im=im.transpose(Image.Transpose.ROTATE_90)
        im.resize((2350,round(im.height*2350/im.width))).save(img)
    subprocess.run([str(cache/'read'),str(img)],check=True)
