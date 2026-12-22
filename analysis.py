"""Paired evaluation; units for resampling are complete passports."""
from readings import load,readvision,guard
from PIL import Image
from pathlib import Path
import numpy as np
import csv,json,statistics
conditions=['clean','blur','mask','stamp']
def assess(key):
    a,b=readvision(key)
    img=np.array(Image.open('data/'+key+'.png'))
    strict=[p if p==q else 0 for p,q in zip(a,b)]
    loose=[p if p==q or q==0 else q if p==0 else 0 for p,q in zip(a,b)]
    flags=[]
    for j in range(12):
        x,y=320+250*(j%2),206+62*(j//2)
        margin=img[y-24:y+24,x-65:x+65][:,np.r_[0:30,100:130]]
        flags.append(np.mean(margin<128)>.02)
    adapt=[s if f else t for s,t,f in zip(strict,loose,flags)]
    return dict(page=a,crop=b,order=guard(a),strict=strict,loose=loose,adapt=adapt,full=guard(adapt)),flags
def stats(pred,truth):
    return [int(np.sum((pred==truth)&(truth!=0))),int(np.sum((pred!=truth)&(truth!=0)&(pred!=0))),
        int(np.sum((pred!=0)&(truth==0))),int(np.sum((pred==0)&(truth!=0))),int(np.sum((pred==0)&(truth==0)))]
def main():
    rows=[]
    for n in range(100):
        for mode in conditions:
            key=f'{n:02}_{mode}'
            m,flags=assess(key)
            truth=load('data/'+key+'.json')
            for j in range(12):
                rows.append(dict(key=key,index=j,y=truth[j] or 0,flag=int(flags[j]),**{k:v[j] for k,v in m.items()}))
    with open('paired.csv','w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    test=rows[20*48:]
    for mode in ['all',*conditions,'Arial','Times']:
        r=[v for v in test if mode=='all' or mode in v['key'] or (mode in ('Arial','Times') and (int(v['key'][:2])%20<10)==(mode=='Arial'))]
        print(mode,len(r),'correct wrong hidden_answer missed hidden_reject risk% coverage%')
        for k in m:
            a,b,c,d,e=stats(np.array([v[k] for v in r]),np.array([v['y'] for v in r]))
            print(k,a,b,c,d,e,round((b+c)*100/max(1,a+b+c),3),round((a+b+c)*100/len(r),2))
    rng=np.random.default_rng(42)
    idx=rng.integers(0,80,(10000,80))
    for k in ['page','strict','full']:
        er=np.array([v[k]!=v['y'] and v[k]!=0 for v in test]).reshape(80,48).sum(axis=1)
        good=np.array([v[k]==v['y'] and v[k]!=0 for v in test]).reshape(80,48).sum(axis=1)
        if k=='page': ref=(er,good)
        for t,b in zip((er,good),ref):
            print(k,int((t-b).sum()),np.percentile((t-b)[idx].sum(axis=1),[2.5,97.5]))
    for k in ['pageSeconds','cropSeconds']:
        print(k,statistics.median(load(p)[k] for p in Path('vision').glob('*.json') if int(p.stem[:2])>=20))
    for mode in conditions:
        print(mode,'flags',sum(v['flag'] for v in test if mode in v['key']))
if __name__=='__main__':main()
