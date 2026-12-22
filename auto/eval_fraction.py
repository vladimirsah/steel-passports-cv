"""Use saved full-page OCR to reproduce the v7 localizer. No label access."""
from pathlib import Path
import json,sys
from PIL import Image
from continuation import locate,read_value,tokens

root=Path(__file__).parent
cache=Path(sys.argv[1])
pred={}
for k in [*json.load(open(root/'transfer/results.json')),*json.load(open(root/'decimal/sources.json'))]:
    im=Image.open(cache/(k+'.png')).convert('L')
    ocr=json.load(open(cache/(k+'.png.json')))
    parts=list(tokens(ocr,*im.size))
    fields,method=locate(im,ocr)
    for f in fields:
        f['scalar']=read_value(f['box'],parts)
    pred[k]={'v7':{'method':method,'fields':fields}}
(root/'fraction/results.json').write_text(json.dumps(pred,indent=2))
