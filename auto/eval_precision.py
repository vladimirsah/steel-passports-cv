"""Use saved full-page OCR to reproduce both localizers. No label access."""
from pathlib import Path
import json,sys
from PIL import Image
from precision import prior,locate,read_value,tokens
from fusion import page_value
root=Path(__file__).parent
cache=Path(sys.argv[1])
pred={}
for k in [*json.load(open(root/'transfer/results.json')),*json.load(open(root/'decimal/sources.json'))]:
    im=Image.open(cache/(k+'.png')).convert('L')
    ocr=json.load(open(cache/(k+'.png.json')))
    parts=list(tokens(ocr,*im.size))
    pred[k]={}
    for model,fn in [('v5',prior),('v6',locate)]:
        fields,method=fn(im,ocr)
        for f in fields:
            z=page_value(f['box'],ocr,*im.size)
            f['scalar']=read_value(f['box'],parts) if model=='v6' else (str(z) if z else None)
        pred[k][model]={'method':method,'fields':fields}
(root/'decimal/results.json').write_text(json.dumps(pred,indent=2))
