"""Exploratory comparison on frozen boxes. Cache only the numeric readings."""
from pathlib import Path
import json,sys,re
def page_value(box,hits,w,h):
    l,t,r,b=box
    s=[v['text'] for v in hits if l<=v['x']*w<r and t<=v['y']*h<b and re.fullmatch('[0-9]{3}',v['text'])]
    return int(s[0]) if len(s)==1 else 0
def fuse(a,b):
    return dict(page=a,crop=b,soft=0 if a*b and a!=b else a or b,strict=a if a==b else 0)
if __name__=='__main__':
    from metrics import root,rows
    p,g,scores=rows()
    path=root/'page.json'
    if len(sys.argv)>2:
        from PIL import Image
        d=Path(sys.argv[2])
        out={}
        for k,item in p.items():
            hits=json.load(open(d/(k+'.png.json')))
            size=Image.open(d/(k+'.png')).size
            out[k]={str(f['row'])+f['role']:page_value(f['box'],hits,*size) for f in item['fields']}
        path.write_text(json.dumps(out,indent=2))
    values=json.load(open(path))
    for f in scores:f.update(fuse(values[f['id']].get(str(f['row'])+f['role'],0),f['auto']))
    for mode in ['page','crop','soft','strict']:
        print(mode,'right wrong missed false_fill joint',*[sum(fn(s['truth'],s[mode],s['iou']) for s in scores) for fn in [
            lambda a,b,i:a==b!=0,lambda a,b,i:a*b and a!=b,lambda a,b,i:a!=0 and b==0,lambda a,b,i:a==0 and b!=0,lambda a,b,i:a==b!=0 and i>=.5]])
    for method in ['text','units','abstain']:
        ss=[s for s in scores if p[s['id']]['method']==method]
        print(method,len(ss),sum(s['iou']>=.5 for s in ss))
