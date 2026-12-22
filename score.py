"""Recompute all metrics from stored answers. Requires only the standard library."""
from pathlib import Path
import json,csv,statistics
from readings import load,readvision,guard
def evaluate(key):
    truth=load('data/'+key+'.json')
    whole,crop=readvision(key)
    base=sum(json.loads(load('raw/'+key+'.json')['response']),[])
    assert len(base)==12 and all(type(j)==int for j in base)
    matched=[a if a==b else 0 for a,b in zip(base,crop)]
    from analysis import assess
    m,flags=assess(key)
    quorum=[q if q and (q==a or q==b) else 0 for q,a,b in zip(base,whole,crop)]
    conditional=[q if (not flag or q==a or q==b) else 0 for q,a,b,flag in zip(base,whole,crop,flags)]
    return truth,dict(page=whole,crop=crop,optical=m['full'],base=base,order=guard(base),agree=matched,both=guard(matched),quorum=guard(quorum),conditional=guard(conditional))
def report(keys):
    rows=[]
    for key in keys:
        truth,methods=evaluate(key)
        for i,y in enumerate(truth):
            rows.append(dict(key=key,index=i,truth=y,**{k:v[i] for k,v in methods.items()}))
    with open('cells.csv','w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    for mode in ('all','clean','blur','mask','stamp'):
        sub=[r for r in rows if mode=='all' or mode in r['key']]
        print(mode,len(sub),'right wrong_visible false_hidden rejected_visible rejected_hidden risk coverage')
        for k in methods:
            a=sum(r[k]==r['truth'] for r in sub)
            b=sum(bool(r[k]) and r['truth']!=None and r[k]!=r['truth'] for r in sub)
            c=sum(bool(r[k]) and r['truth']==None for r in sub)
            d=sum(not r[k] and r['truth']!=None for r in sub)
            e=len(sub)-a-b-c-d
            print(k,a,b,c,d,e,round(100*(b+c)/max(1,a+b+c),2),round(100*(a+b+c)/len(sub),2))
    for k in ['wall','pageSeconds','cropSeconds']:
        times=[load(('raw/' if k=='wall' else 'vision/')+key+'.json')[k] for key in keys]
        print(k,statistics.median(times))
if __name__=='__main__':
    report(sorted(p.stem for p in Path('raw').glob('*.json')))
