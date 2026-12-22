from pathlib import Path
from decimal import Decimal
import json,hashlib
from metrics import iou
base=Path(__file__).parent
root=base/'decimal'
for line in (root/'frozen.sha256').read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256((base/Path(name).name).read_bytes()).hexdigest()==digest
pred=json.load(open(root/'results.json'));labels={};sha=set()
for group in ['.','test','level2','transfer','decimal']:
    g=json.load(open(base/group/'labels.json'));hashes=json.load(open(base/group/'hashes.json'))
    assert set(g)==set(hashes)==set(json.load(open(base/group/'sources.json')))
    assert not sha.intersection(hashes.values()) and len(set(hashes.values()))==len(hashes)
    sha.update(hashes.values());labels.update(g)
assert set(pred)==set(labels)
def horizontal(a,b):
    return max(0,min(a[2],b[2])-max(a[0],b[0]))/(max(a[2],b[2])-min(a[0],b[0]))
def stats(keys,mode):
    counts=[0]*12
    for k in keys:
        p=pred[k][mode]['fields']
        index={(v['role'],v['row']):v for v in p}
        assert len(index)==len(p)
        counts[0]+=len(labels[k]);counts[1]+=len(p)
        for f in labels[k]:
            v=index.get((f['role'],f['row']))
            j=iou(v['box'],f['box']) if v else 0
            x=horizontal(v['box'],f['box']) if v else 0
            t=f['value'];a=v['scalar'] if v else None
            ok=bool(t and a and Decimal(a)==Decimal(str(t)))
            for i,b in enumerate([j>=.5,j>=.75,x>=.75,x>=.90,bool(t),ok,bool(t and a and not ok),ok and j>=.5,t==0 and a is not None,bool(t and a and '.' in a and ok)]):counts[2+i]+=b
    return counts
old=[k for k in labels if k not in g]
dec=[k for k in g if g[k] and g[k][0]['decimal']]
print('group version refs output J50 J75 X75 X90 scalar exact wrong joint blank_filled exact_with_separator')
for cohort,keys in [('old',old),('paired',['6016','6019','6201','6202','6203']),('prior_decimal',['1700','6014','6017']),('new',g),('decimal',dec),('other',[k for k in g if k not in dec])]:
    for m in ['v5','v6']:print(cohort,m,*stats(keys,m))
for k in g:print(k,pred[k]['v6']['method'],stats([k],'v5')[2],'=>',*stats([k],'v6'))
