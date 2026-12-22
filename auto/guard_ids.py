"""Exploratory safeguards after comparison on earlier material. Use fresh Vision cache."""
from id_grid import grid
from identity import identifiers
from address3 import windows
from split_ids import analyze
from PIL import Image
from pathlib import Path
import json,sys

def guarded(p,d):
    if not d['anchor']:return analyze(p,d)
    obs,ids=d['anchor'],d['ids']
    if len(d['trace'])==1:
        col=d['trace'][0][2]
        if abs(col[0][0]-min(r[1] for r in obs))<=15:
            obs,ids=grid(d)
    if ids:return obs,ids
    with Image.open(p) as im:w,h=im.size
    candidates=[]
    for i,(l,t,r,b) in enumerate(windows(w,h)):
        f=p.with_name(p.stem+'-tile'+str(i)+'.png.json')
        if not f.exists():continue
        hits=[dict(z,x=(l+z['x']*(r-l))/w,y=(t+z['y']*(b-t))/h) for z in json.loads(f.read_text())]
        _,alt,_=identifiers(obs,hits,w,h)
        if alt:candidates.append(alt)
    return obs,max(candidates,key=len,default={})

def batch(p,data):
    return {k:guarded(p/(k+'.png'),v) for k,v in data.items()}
if __name__=='__main__':
    data=json.loads((Path(__file__).parent/'fourth'/sys.argv[2]).read_text())
    print(json.dumps(batch(Path(sys.argv[1]),data),ensure_ascii=False))
