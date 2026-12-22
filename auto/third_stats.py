"""Audit locked outputs. Evaluation only, no OCR or web."""
from address import assign
from decimal import Decimal
from collections import Counter
import json,hashlib
from pathlib import Path
root=Path(__file__).parent
b=root/'blind'
def load(name):return json.load(open(b/(name+'.json')))
def digest(data):return hashlib.sha256(data).hexdigest()
for file in ['frozen','frozen2','labels','labels2']:
    for line in (b/(file+'.sha256')).read_text().splitlines():
        h,name=line.split()
        path=(root/name if file.startswith('frozen') else b/Path(name).name)
        assert digest(path.read_bytes())==h
a=load('labels');z=load('labels2')
for e in load("errata"):
    f,=[t for t in a[e["key"]] if t["role"]==e["role"] and t["row"]==e["row"]]
    assert f["value"]==e["from"]
    f["value"]=e["to"]
assert not a.keys() & z.keys()
assert set(load('sources'))=={k.split('-')[0] for k in [*a,*z]}
for file,logs in [('first','sealed'),('second','sealed2')]:
    hashes={k:h for k,r,h in (s.split() for s in (b/logs).read_text().splitlines())}
    for k,item in load(file).items():assert digest(json.dumps(item).encode())==hashes[k]
old={}
for d in ['.','test','level2','transfer','decimal']:old.update(json.load(open(root/d/'labels.json')))
def num(x):return Decimal(str(x))
def tag(t,ref):
    x,y,v,r,j=t
    origin=[f for f in ref if f['box'][0]<=x<f['box'][2] and f['box'][1]<=y<f['box'][3]]
    if len(origin)!=1 or not origin[0]['value']:return 'out'
    f=origin[0];same=(r,j)==(f['role'],f['row'])
    if num(v)!=num(f['value']):return 'digit' if same else 'both'
    if same:return 'ok'
    if any((r,j)==(u['role'],u['row']) and u['value'] and num(v)==num(u['value']) for u in ref):return 'hidden'
    return 'wrong'
prior={**old,**a,**z}
b=root/'third'
for file in ['frozen','labels']:
    for line in (b/(file+'.sha256')).read_text().splitlines():
        h,name=line.split()
        assert digest(((root if file=='frozen' else b)/name).read_bytes())==h
new=load('labels');plants=load('plants');obs=load('out');pre=load('prior')
assert set(new)==set(plants)==set(obs)
assert set(prior)==set(pre)
assert set(load('sources'))=={k.split('-')[0] for k in new}
sealed={k:h for k,r,h,t in (s.split() for s in (b/'sealed').read_text().splitlines())}
for k,o in obs.items():assert digest(json.dumps(o).encode())==sealed[k]
cols='pages empty fields answers ok wrong hidden digit both out lost pages_ok'.split()
print('group version policy',*cols)
def report(group,ref,out,keys,v='v3',m='G'):
    c=Counter()
    for k in keys:
        d=out[k]
        if d['v2']:assert d['v2']==d['v3']==d['clean']
        ans=assign(d[v],m)
        assert len(set((t[3],t[4]) for t in ans))==len(ans)
        a=Counter(tag(t,ref[k]) for t in ans)
        c.update(a)
        c.update(pages=1,empty=int(not ans),fields=sum(bool(t['value']) for t in ref[k]),answers=len(ans),pages_ok=int(a['ok']>0))
        c['lost']+=sum(bool(f['value']) and not any((t[3],t[4])==(f['role'],f['row']) for t in ans) for f in ref[k])
    print(group,v,m,*[c[t] for t in cols])
for g,ids in [('old',old),('first',a),('second',z),('SIGOSA',['28-186']),('IPSCO',['26-105'])]:
    for v in ['v2','clean','v3']:report(g,prior,pre,ids,v)
for m in 'BUG':report('locked',new,obs,new,'v3',m)
for k,(l,c,r,y,h) in load('errata').items():
    for t in new[k]:
        top=y+t['row']*h
        t['box']=[l if t['role']=='Y' else c,top,c if t['role']=='Y' else r,top+h]
for g,ids in [('audit',new),('clear',sorted(set(new)-{'24-7','24-9','24-16'})),('added',[k for k in new if obs[k]['v3'] and not obs[k]['v2']])]:
    for v in ['v2','clean','v3']:
        for m in 'BUG':report(g,new,obs,ids,v,m)
for plant in sorted(set(plants.values())):
    for v in ('v2','v3'):report(plant.replace(' ','_'),new,obs,[k for k in new if plants[k]==plant],v)
for k in new:
    for m in 'BG':report(k,new,obs,[k],'v3',m)
from prefix import exclude_prefix
marks=load('markers')
for g,ids,ref,d in [('old',old,prior,pre),('first',a,prior,pre),('second',z,prior,pre),('third',new,new,obs)]:
    result={k:{'v3':exclude_prefix(d[k]['v3'],marks[g][k]),'v2':[]} for k in ids}
    report('post_'+g,ref,result,ids)
    for k in ids:
        if result[k]['v3']!=d[k]['v3']:report('post_'+g+'_'+k,ref,result,[k])
    if g!='third':assert all(d[k]['v3']==result[k]['v3'] for k in ids)
    else:
        report('post_clear',ref,result,sorted(set(ids)-{'24-7','24-9','24-16'}))
        for k in ids:
            for t in assign(d[k]['v3'],'G'):
                if tag(t,ref[k])=='hidden':print('hidden',k,*t)
