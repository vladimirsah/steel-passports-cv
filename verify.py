"""Integrity checks for the supplied archive. No network or inference required."""
from pathlib import Path
import csv,json,hashlib
from collections import Counter
from analysis import assess,conditions
from score import evaluate
from readings import load
for i in range(100):
    clean=load(f'data/{i:02}_clean.json')
    assert all(230<=a<=540 and 45<=b-a<=210 for a,b in zip(clean[::2],clean[1::2]))
    for kind in conditions:
        key=f'{i:02}_{kind}'
        y=load('data/'+key+'.json')
        assert len(y)==12 and y.count(None)==(3 if kind=='mask' else 0)
        assert all(t is None or t==s for s,t in zip(clean,y))
        assert len(load('vision/'+key+'.json')['cells'])==12
rows=list(csv.DictReader(open('paired.csv')))[960:]
assert len(rows)==3840
totals={}
for method in ('page','crop','order','strict','loose','adapt','full'):
    errors=sum(r[method]!='0' and r[method]!=r['y'] for r in rows)
    checks=sum(r[method]=='0' and r['y']!='0' for r in rows)
    totals[method]=checks,errors
assert totals['full']==(408,16) and totals['page']==(276,27)
for k in range(10001):
    cost=k/100
    best=min(totals,key=lambda m: totals[m][0]+cost*totals[m][1])
    assert best==('loose' if cost<231/8 else 'full' if cost<417/13 else 'strict')
for i in [*range(20,25),*range(30,35)]:
    for mode in conditions:
        y,m=evaluate(f'{i:02}_{mode}')
        assert all(len(v)==12 for v in m.values())
print('400 optical and 40 multimodal records checked. Costs:',totals)
vlm=list(csv.DictReader(open('cells.csv')))
assert len(vlm)==480
for key,expected in [('base',(445,5,3,0)),('quorum',(422,0,0,28))]:
    good=sum(r[key]==r['truth'] for r in vlm)
    hidden=sum(r[key]!='0' and r['truth']=='' for r in vlm)
    wrong=sum(r[key]!='0' and r['truth']!='' and r[key]!=r['truth'] for r in vlm)
    rejected=sum(r[key]=='0' and r['truth']!='' for r in vlm)
    assert (good,wrong,hidden,rejected)==expected
