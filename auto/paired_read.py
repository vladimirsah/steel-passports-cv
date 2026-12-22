"""Exploratory post-test analysis of compound fields, separate from fixed localization."""
from pathlib import Path
import re,json,sys
from metrics import iou
from fusion import fuse
def pair_value(box,hits,w,h):
    l,t,r,b=box
    vals=[]
    for v in hits:
        if l<=v['x']*w<r and t<=v['y']*h<b:
            m=re.fullmatch(r'([0-9]{3})\s*/\s*([0-9]{3})',v['text'].strip())
            if m:vals.append(list(map(int,m.groups())))
    return vals[0] if len(vals)==1 else None
if __name__=='__main__':
    root=Path(__file__).parent/'transfer'
    def read(name):return json.load(open(root/(name+'.json')))
    pred=read('results');gold=read('labels');pairs=read('pairs')
    if len(sys.argv)>1:
        from PIL import Image
        cache=Path(sys.argv[1])
        values={}
        for k in gold:
            hits=json.load(open(cache/(k+'.png.json')))
            size=Image.open(cache/(k+'.png')).size
            values[k]={str(f['row'])+f['role']:pair_value(f['box'],hits,*size) for f in pred[k]['v5']['fields']}
        (root/'pair_values.json').write_text(json.dumps(values,indent=2))
    values=read('pair_values')
    counts={a:[0]*4 for a in ('page','crop','soft','strict','pair')}
    for k,fields in gold.items():
        for f in fields:
            p=next((x for x in pred[k]['v5']['fields'] if (x['row'],x['role'])==(f['row'],f['role'])),None)
            j=iou(f['box'],p['box']) if p else 0
            key=str(f['row'])+f['role']
            t=f['value']
            if t is None:
                t=pairs[k][f['row']][int(f['role']=='T')]
                res={'pair':values[k].get(key)}
            else:res=fuse(p['page'],p['ocr']) if p else fuse(0,0)
            for mode,v in res.items():
                c=counts[mode];c[0 if t==v else 1 if v else 2]+=1
                if t==v and j>=.5:c[3]+=1
    print('mode exact wrong abstain joint')
    for mode,c in counts.items():print(mode,*c)
