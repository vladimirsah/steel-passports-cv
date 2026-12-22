"""Audit the sealed sixth run and the separate relabelling of fifth-series gains."""
import contextlib, io, json, statistics
with contextlib.redirect_stdout(io.StringIO()):
    import fifth_stats as f

base=f.ROOT/'sixth'
def read(key): return f.read('sixth/'+key)
for file,path in [('frozen',f.ROOT),('labels',base)]:
    for line in (base/(file+'.sha256')).read_text().splitlines():
        digest,name=line.split()
        assert f.sha((path/name).read_bytes())==digest,name
pages=read('pages')
sealed={k:h for h,k in (line.split() for line in (base/'predhash').read_text().splitlines())}
answers=read('output')
assert pages.keys()==sealed.keys()==answers.keys()
assert {k.split('-')[0] for k in pages}==set(read('sources'))
for k,v in answers.items():
    assert sealed[k]==f.sha(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()),k
labels=read('labels')
for k,fields in labels.items():
    assert 0<len(fields)<=20 and len(fields)%2==0
    assert {(q['role'],q['row']) for q in fields}=={(r,i) for r in 'YT' for i in range(len(fields)//2)}
    for q in fields:
        l,t,r,b=q['box']
        assert 0<=l<r<=2350 and 0<=t<b and q['value']>0
print('columns',*f.cols)
print('paired series from to pages plants gains losses delta_pp min_pp max_pp')
plants={k:v[0] for k,v in pages.items()}
rows=f.series(6,labels,plants,{'5':answers})
for a,v in rows.items():
    rates=[]
    for p in sorted(set(plants.values())):
        block={k:c for k,c in v.items() if plants[k]==p}
        print('plant',p,a,f.totals(block))
        rates.append(100*sum(c['ok'] for c in block.values())/sum(c['N'] for c in block.values()))
    print('macro',a,round(statistics.mean(rates),3))
for k in pages: print('page',k,*(a+'='+f.totals({k:v[k]}) for a,v in rows.items()))

def iou(a,b):
    def area(x):return (x[2]-x[0])*(x[3]-x[1])
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return inter/(area(a)+area(b)-inter)

orig=f.read('fifth/labels')
alt=read('independent')
obs={k:v[1] for k,v in f.read('fifth/output').items()}
assert set(alt)=={k for k in orig if f.metrics(obs[k],orig[k],'U')['ok']>f.metrics(obs[k],orig[k],'B')['ok']}
def indexed(group):
    return {(k,x['role'],x['row']):x for k in alt for x in group[k]}
a,b=indexed(orig),indexed(alt)
common=a.keys()&b.keys()
print('original, repeat, common, equal, median IoU',len(a),len(b),len(common),
      sum(a[k]['value']==b[k]['value'] for k in common),
      round(statistics.median(iou(a[k]['box'],b[k]['box']) for k in common),4))
print('disputed addresses',sorted(a.keys()^b.keys()))
for name,ref in [('original',orig),('replacement',{**orig,**alt}),('omitted',{k:v for k,v in orig.items() if k not in alt})]:
    for mode in 'BUG':
        print(name,mode,f.totals({k:f.metrics(obs[k],v,mode) for k,v in ref.items()}))
for omit in [('26-48','26-56'),('26-48','26-56','13-29')]:
    for mode,r in rows.items():
        print('exclude',*omit,mode,f.totals({k:c for k,c in r.items() if k not in omit}))
