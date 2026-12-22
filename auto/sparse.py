"""Optional second OCR for small isolated content. Preserve full-page coordinates."""
from PIL import ImageOps
from pathlib import Path
import json,subprocess
def tight(im,path,reader=None):
    rect=im.point(lambda i:255 if i<195 else 0).getbbox()
    if not rect:return []
    x,y,r,b=rect
    if (r-x)*(b-y)>.25*im.width*im.height:return []
    path=Path(path)
    crop=ImageOps.expand(im.crop(rect),32,fill=255)
    if reader:
        crop.resize((crop.width*2,crop.height*2)).save(path)
        subprocess.run([str(reader),str(path)],check=True)
    hits=json.loads(Path(str(path)+'.json').read_text())
    for v in hits:
        v['x']=(v['x']*crop.width+x-32)/im.width
        v['y']=(v['y']*crop.height+y-32)/im.height
        v['w']*=crop.width/im.width;v['h']*=crop.height/im.height
    return hits
