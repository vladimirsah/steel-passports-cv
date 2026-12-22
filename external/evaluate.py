import csv,sys
from pathlib import Path
here=Path(__file__).parent
sys.path.insert(0,str(here.parent))
from readings import guard
r=[{k:int(v) for k,v in row.items() if k not in ['x','y','halfheight']} for row in csv.DictReader(open(here/'observations.csv'))]
for dpi in [72,120,300]:
    rows=[a for a in r if a['dpi']==dpi]
    assert len(rows)==70
    y=[a['truth'] for a in rows]
    print(dpi,'correct wrong missed empty-true empty-false')
    for crop,flag in [('crop','flag'),('shifted','shiftflag')]:
        page=[a['pageOCR'] for a in rows]
        c=[a[crop] for a in rows]
        st=[a if a==b else 0 for a,b in zip(page,c)]
        so=[a if a==b or not b else b if not a else 0 for a,b in zip(page,c)]
        ad=guard([a if row[flag] else b for a,b,row in zip(st,so,rows)])
        for k,v in dict(page=page,fragment=c,strict=guard(st),soft=guard(so),adaptive=ad).items():
            print(crop,k,sum(x==t!=0 for x,t in zip(v,y)),sum(x!=t and bool(x and t) for x,t in zip(v,y)),sum(not x and bool(t) for x,t in zip(v,y)),sum(x==t==0 for x,t in zip(v,y)),sum(bool(x) and not t for x,t in zip(v,y)))
