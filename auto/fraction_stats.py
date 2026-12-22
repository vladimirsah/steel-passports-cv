from pathlib import Path
from decimal import Decimal
import json,hashlib
from metrics import iou
base=Path(__file__).parent
root=base/'fraction'
pred=json.load(open(root/'results.json'));labels={};sha=set()
for group in ['.','test','level2','transfer','decimal']:
    g=json.load(open(base/group/'labels.json'));hashes=json.load(open(base/group/'hashes.json'))
    assert set(g)==set(hashes)==set(json.load(open(base/group/'sources.json')))
    assert not sha.intersection(hashes.values()) and len(set(hashes.values()))==len(hashes)
    sha.update(hashes.values());labels.update(g)
assert set(pred)==set(labels)
for k,p in json.load(open(base/'decimal/results.json')).items():pred[k]['v6']=p['v6']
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
    for m in ['v6','v7']:print(cohort,m,*stats(keys,m))
for k in labels:
    if pred[k]['v6']!=pred[k]['v7']:print(k,stats([k],'v6'),stats([k],'v7'))
import statistics as st
rows=[];dist=[];reverse=0
for k,ref in labels.items():
    if not ref:continue
    cols={f['role']:(f['box'][0]+f['box'][2])/2 for f in ref if f['row']==0}
    assert len(cols)==2
    rows.append(len(ref)/2);reverse+=cols['Y']>cols['T']
    dist.append(abs(cols['Y']-cols['T'])/2350)
print('positive, six rows, median rows, T left, median gap%',len(rows),rows.count(6),st.median(rows),reverse,round(100*st.median(dist),2))
from test_records import evaluate
truth=json.load(open(root/'lab.json'))
truth.update({'81':[['539.9','769.5']],'86':[['52.5','71.9'],['51.3','68.8']]*2,'87':[['66.0','73.4']]})
res=evaluate()
truth['copy']=truth['81']
assert set(res)==set(truth)
for group,keys in [('de',[str(i) for i in range(106,121)]),('se',['67']),('mill MPa',['81']),('mill ksi',['86','87']),('copy',['copy'])]:
    for j in (1,2):
        total=good=bad=0
        for k in keys:
            unit=res[k][0]
            assert unit==('ksi' if k in ['86','87'] else 'MPa')
            actual=res[k][j]
            ref=truth[k]
            if actual!=ref:print(k,actual)
            assert len(actual)<=len(ref)
            for i,pair in enumerate(ref):
                for col,t in enumerate(pair):
                    if Decimal(t)%1==0:continue
                    val=actual[i][col] if i<len(actual) else None
                    total+=1;good+=val==t;bad+=bool(val and val!=t)
        print(group,j,'nonzero, exact strings, wrong, absent',total,good,bad,total-good-bad)
