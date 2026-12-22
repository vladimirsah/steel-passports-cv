"""Generate results independently of the field labels. Use original raster/OCR cache."""
import json,sys
from pathlib import Path
from PIL import Image
from adaptive import locate
from hierarchy import refine
from fusion import page_value
import run
base=Path(__file__).parent
run.cache=cache=Path(sys.argv[1]).resolve()
out={}
saved=json.load(open(base/'level2/results.json'))
for k in [*saved,*json.load(open(base/'transfer/sources.json'))]:
    im=Image.open(cache/(k+'.png')).convert('L')
    ocr=json.load(open(cache/(k+'.png.json')))
    out[k]={}
    for mode,fn in [('v4',refine),('v5',locate)]:
        fields,method=fn(im,ocr)
        prev=saved[k]['new']['fields'] if k in saved else out[k].get('v4',{}).get('fields',[])
        same=[(v['role'],v['row'],v['box']) for v in prev]==[(v['role'],v['row'],v['box']) for v in fields]
        if mode=='v4' and k in saved:assert same
        if same:fields=prev
        else:
            run.read_fields(k,im,fields,mode)
            for f in fields:f['page']=page_value(f['box'],ocr,*im.size)
        out[k][mode]=dict(fields=fields,method=method)
    if k not in saved or out[k]['v4']!=out[k]['v5']:print(k,[(f['method'],len(f['fields'])) for f in out[k].values()],flush=True)
json.dump(out,open(base/'transfer/results.json','w'),indent=2)
