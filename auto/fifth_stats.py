"""Offline audit. One row per page and policy, paired leave-one-manufacturer-out."""
from pathlib import Path
from collections import Counter
import json, hashlib, io, contextlib, sys
from address import assign
with contextlib.redirect_stdout(io.StringIO()):
    import third_stats as t
ROOT=Path(__file__).resolve().parent
b=ROOT/'fifth'
def read(name):return json.loads((ROOT/(name+'.json')).read_text())
def sha(data):return hashlib.sha256(data).hexdigest()
def verify(f,base):
    for line in (b/f).read_text().splitlines():
        h,k=line.split()
        assert sha((base/k).read_bytes())==h,k
def metrics(obs,labels,mode):
    a=assign(obs,mode)
    valid={(x['role'],x['row']) for x in labels if x['value']}
    assert len({tuple(v[3:]) for v in a})==len(a)
    c=Counter(N=len(valid),A=len(a),blank=int(not a))
    for z in a:
        tag=t.tag(z,labels)
        if tag in ('wrong','hidden'):
            c['S' if tuple(z[3:]) in valid else 'E']+=1
            c['H']+=int(tag=='hidden')
        else:c[tag]+=1
    assert c['A']==sum(c[x] for x in 'ok S E digit both out'.split())
    return c
cols='N A ok S H E digit both out blank'.split()
def totals(rows):
    c=sum(rows.values(),Counter())
    return ' '.join(str(c[x]) for x in cols)
def compare(name,rows,plants,a,b):
    keys=list(plants)
    delta={k:rows[b][k]['ok']-rows[a][k]['ok'] for k in keys}
    def diff(keep):
        n=sum(rows[a][k]['N'] for k in keep)
        return 100*sum(delta[k] for k in keep)/n
    loss={p:diff([k for k in keys if plants[k]!=p]) for p in sorted(set(plants.values()))}
    print('paired',name,a,b,len(keys),len(loss),sum(x>0 for x in delta.values()),sum(x<0 for x in delta.values()),f'{diff(keys):.3f}',f'{min(loss.values()):.3f}',f'{max(loss.values()):.3f}')
    print('changes',[(k,plants[k],v) for k,v in delta.items() if v])
    for p,d in loss.items(): print('omit',p,f'{d:.3f}')
def series(name,ref,plants,streams):
    assert ref.keys()==plants.keys()
    rows={}
    for version,stream in streams.items():
        assert ref.keys()==stream.keys()
        for policy in 'BUG':
            label=version+policy
            rows[label]={k:metrics(stream[k],v,policy) for k,v in ref.items()}
            print('series',name,label,totals(rows[label]))
        compare(name,rows,plants,version+'B',version+'U')
    if name==5:
        compare(name,rows,plants,'4G','5G')
        for p in sorted(set(plants.values())):
            for a,r in rows.items():
                print('plant',p,a,totals({k:c for k,c in r.items() if plants[k]==p}))
        for k in plants:
            print('page',k,*(a+'='+totals({k:r[k]}) for a,r in rows.items()))
    return rows
print('columns',*cols)
print('paired series from to pages plants gains losses delta_pp min_pp max_pp')
plants2={'31-290':'Trinity','31-292':'Trinity','31-301':'SIGOSA','28-186':'SIGOSA','26-100':'Beshert','26-105':'IPSCO'}
series(2,t.z,plants2,{'2':{k:v[1] for k,v in read('blind/second').items()}})
series(3,t.new,t.plants,{'3':{k:v['v3'] for k,v in t.obs.items()}})
series(4,read('fourth/labels'),read('fourth/plants'),{'4':{k:v['anchor'] for k,v in read('fourth/out').items()}})
if '--previous' in sys.argv:sys.exit()
verify('frozen.sha256',ROOT)
verify('manifest.sha256',ROOT)
verify('labels.sha256',b)
data=read('fifth/output')
sealed={k:h for h,k in (v.split() for v in (b/'predhash').read_text().splitlines())}
assert sealed.keys()==data.keys()
for k,v in data.items():
    assert sealed[k]==sha(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()),k
pages=read('fifth/pages')
ref=read('fifth/labels')
assert {k.split('-')[0] for k in pages}==set(read('fifth/sources'))
for k,f in ref.items():
    assert len(f)<=20 and len(f)>0 and len(f)%2==0
    assert {(q['row'],q['role']) for q in f}=={(i,r) for i in range(len(f)//2) for r in 'YT'}
    for z in f:
        l,y,r,h=z['box']
        assert 0<=l<r<=2350 and 0<=y<h
series(5,ref,{k:v[0] for k,v in pages.items()},{str(i+4):{k:v[i] for k,v in data.items()} for i in (0,1)})
