"""Exploratory single-deletion analysis on complete reference columns, no OCR."""
from collections import Counter
import json
from pathlib import Path

def risk(col):
    n=len(col)
    total=n*(n-1)//2
    hidden=sum(j for j in range(1,n) if col[j]==col[j-1])
    # Enumerate deleted indices separately to verify the closed form.
    cases=[(i,j) for i in range(n) for j in range(i+1,n)]
    assert total==len(cases)
    assert hidden==sum(col[j]==col[j-1] for i,j in cases)
    return Counter(deletions=n,shifts=total,hidden=hidden)

def calculate(folder,omit=()):
    root=Path(__file__).parent/folder
    pages=json.loads((root/'pages.json').read_text())
    labels=json.loads((root/'labels.json').read_text())
    groups={}
    for k,fields in labels.items():
        if k in omit:continue
        plant=pages[k][0]
        c=groups.setdefault(plant,Counter())
        part=Counter()
        for role in 'YT':
            col=sorted((z['row'],z['value']) for z in fields if z['role']==role)
            assert [i for i,v in col]==list(range(len(fields)//2))
            part.update(risk([v for i,v in col]))
        c.update(part)
        c['pages']+=1
        c['at_risk']+=int(part['hidden']>0)
    allrows=sum(groups.values(),Counter())
    for name,c in sorted(groups.items()):print(folder,name,dict(c))
    print(folder,'total',dict(allrows),'hidden_pct',round(100*allrows['hidden']/allrows['shifts'],2))
    return groups

if __name__=='__main__':
    data=[calculate(s) for s in ('fifth','sixth','seventh')]
    whole=sum((c for g in data for c in g.values()),Counter())
    print('total',dict(whole))
    for g in data:
        for name,c in sorted(g.items()):
            v=whole-c
            print('omit',name,round(100*v['hidden']/v['shifts'],2))
    strict=[calculate(s,exclude) for s,exclude in [('fifth',[]),('sixth',['13-29','26-48','26-56']),('seventh',['37-45','42-100'])]]
    clean=sum((c for g in strict for c in g.values()),Counter())
    print('strict',dict(clean))
    print('strict without largest contributor',dict(clean-strict[0]['Al Ghurair Iron & Steel']))
