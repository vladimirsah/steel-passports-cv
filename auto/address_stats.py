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
def score(k,v,ref,mode):
    method,obs,preds=v
    ans=assign(obs,mode);assert ans==preds[mode]
    assert len(set((t[3],t[4]) for t in ans))==len(ans)
    c=Counter(tag(t,ref) for t in ans)
    c.update(pages=1,empty=int(not ans),fields=sum(bool(t['value']) for t in ref),answers=len(ans))
    c['lost']=sum(bool(f['value']) and not any((t[3],t[4])==(f['role'],f['row']) for t in ans) for f in ref)
    before={tuple(t[:4]) for t in ans if tag(t,ref)=='ok'}
    for drop in [[i] for i in range(len(obs))]+[[i for i,t in enumerate(obs) if t[4]==j] for j,n in Counter(t[4] for t in obs).items() if n==2]:
        remaining=[t for i,t in enumerate(obs) if i not in drop]
        after=assign(remaining,mode)
        name='one' if len(drop)==1 else 'two'
        c[name]+=1
        new=[tag(t,ref) for t in after if tuple(t[:4]) in before and tag(t,ref)!='ok']
        c[name+'err']+=len(new);c[name+'hid']+=new.count('hidden')
    return c
keys='pages empty fields answers ok wrong hidden digit both out lost one oneerr onehid two twoerr twohid'.split()
print('group policy',*keys)
for name,ref,subset in [('old',old,old),('first',a,a),('tuned',a,a),('second',z,z),('new',z,[k for k in z if k not in ['31-290','31-292']]),('repeat',z,['31-290','31-292'])]:
    pred=load(name if name not in ('new','repeat') else 'second')
    assert set(pred)==set(ref)
    for mode in 'BUG':
        c=sum((score(k,pred[k],ref[k],mode) for k in subset),Counter())
        print(name,mode,*[c[t] for t in keys])
for name,ref in [('first',a),('tuned',a),('second',z)]:
    for k,v in load(name).items():
        c=score(k,v,ref[k],'G')
        print(name,k,*[c[t] for t in keys])
print('before detection: group policy trials initially_correct_remaining moved lost hidden')
for group,ref in [('old',old),('second',z)]:
    pred=load(group)
    for mode in 'BUG':
        c=Counter()
        for k,cases in load('upstream')[group].items():
            obs=pred[k][1]
            for i,new in cases:
                c['trials']+=1
                remaining={tuple(t[:3]) for j,t in enumerate(obs) if j!=i}
                correct={tuple(t[:3]) for t in assign(obs,mode) if tuple(t[:3]) in remaining and tag(t,ref[k])=='ok'}
                after={tuple(t[:3]):tag(t,ref[k]) for t in assign(new,mode)}
                c['base']+=len(correct)
                c['lost']+=len(correct-after.keys())
                c['shift']+=sum(after[t] in ('wrong','hidden') for t in correct & after.keys())
                c['hidden']+=sum(after[t]=='hidden' for t in correct & after.keys())
        print(group,mode,*[c[t] for t in ['trials','base','shift','lost','hidden']])
# Paired intersection removes different denominators across methods.
for group,ref in [('old',old),('second',z)]:
    pred=load(group)
    c=Counter()
    for k,cases in load('upstream')[group].items():
        obs=pred[k][1]
        ids=set.intersection(*[{tuple(t[:3]) for t in assign(obs,m) if tag(t,ref[k])=='ok'} for m in 'BUG'])
        for i,new in cases:
            common=ids-{tuple(obs[i][:3])}
            c['base']+=len(common)
            for m in 'BUG':
                tags={tuple(t[:3]):tag(t,ref[k]) for t in assign(new,m)}
                c[m]+=sum(tags.get(key) in ('hidden','wrong') for key in common)
                c[m+'h']+=sum(tags.get(key)=='hidden' for key in common)
            c['lost']+=len(common-tags.keys())
    print('shared',group,dict(c))
