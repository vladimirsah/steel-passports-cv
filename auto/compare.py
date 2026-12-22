"""Paired original / hierarchical predictions. No labels read."""
from pathlib import Path
import json,sys
from PIL import Image
import run
from hierarchy import refine,baseline
from fusion import page_value
base=Path(__file__).parent
run.cache=cache=Path(sys.argv[1]).resolve()
out={}
for group in ['.','test','level2']:
    for k in json.load(open(base/group/'sources.json')):
        im=Image.open(cache/(k+'.png')).convert('L')
        ocr=json.load(open(cache/(k+'.png.json')))
        out[k]={}
        for mode,fn in [('old',baseline),('new',refine)]:
            fields,method=fn(im,ocr)
            if mode=='new' and [f['box'] for f in fields]==[f['box'] for f in out[k]['old']['fields']]:
                fields=out[k]['old']['fields']
            else:
                if mode=='old' and group!='level2':
                    saved=json.load(open(base/group/'predictions.json'))[k]['fields']
                    assert [f['box'] for f in fields]==[f['box'] for f in saved]
                    fields=saved
                else:run.read_fields(k,im,fields,mode)
                for f in fields:f['page']=page_value(f['box'],ocr,*im.size)
            out[k][mode]=dict(fields=fields,method=method)
        if group=='level2' or out[k]['old']!=out[k]['new']:print(k,[(p['method'],len(p['fields'])) for p in out[k].values()],flush=True)
json.dump(out,open(base/'level2/results.json','w'),indent=2)
