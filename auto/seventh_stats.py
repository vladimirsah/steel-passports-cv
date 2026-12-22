"""Reproduce the seventh comparison and prepare the separate manual audit."""
import contextlib,io,json,hashlib,sys,statistics
from pathlib import Path
from collections import Counter
from align_rows import align
with contextlib.redirect_stdout(io.StringIO()):
    import fifth_stats as f

base=f.ROOT/'seventh'
def read(n,name):
    return f.read({5:'fifth',6:'sixth',7:'seventh'}[n]+'/'+name)

def checksum():
    for name,p in [('frozen',f.ROOT),('labels',base)]:
        for line in (base/(name+'.sha256')).read_text().splitlines():
            h,k=line.split()
            assert f.sha((p/k).read_bytes())==h,k
    stream=read(7,'output')
    lines=(base/'predhash').read_text().splitlines()
    assert [s.split()[1] for s in lines]==list(stream)==list(read(7,'pages'))
    for line in lines:
        h,k=line.split()
        assert h==f.sha(json.dumps(stream[k],ensure_ascii=False,separators=(',',':')).encode())
    sources=read(7,'sources')
    assert set(sources)=={k.split('-')[0] for k in stream}
    assert not {x[1] for x in sources.values()} & {v[1] for i in [5,6] for v in read(i,'sources').values()}

def calculate(stream,ref):
    assert stream.keys()==ref.keys()
    rows={a:{} for a in 'BUGD'}
    for k,data in stream.items():
        aligned=align(data)
        assert sorted(v[:4] for v in aligned)==sorted(v[:4] for v in data)
        for a in rows:
            rows[a][k]=f.metrics(aligned if a=='D' else data,ref[k],'G' if a=='D' else a)
    return rows

def audit(n,stream,ref,plants):
    rows=calculate(stream,ref)
    for a,r in rows.items():
        rates=[]
        for p in sorted(set(plants.values())):
            sub={k:v for k,v in r.items() if plants[k]==p}
            rates.append(100*sum(c['ok'] for c in sub.values())/sum(c['N'] for c in sub.values()))
            if n==7: print('plant',p,a,f.totals(sub))
        print('series',n,a,f.totals(r),'macro',round(statistics.mean(rates),3))
    f.compare(n,rows,plants,'B','U')
    f.compare(n,rows,plants,'D','U')
    if n==7:
        areas=read(7,'areas')
        assert areas.keys()==stream.keys()
        reasons=Counter()
        for k,data in stream.items():
            fields=ref[k]
            assert 0<len(fields)<=20 and len(fields)%2==0
            assert {(q['role'],q['row']) for q in fields}=={(r,i) for r in 'YT' for i in range(len(fields)//2)}
            l,t,r,b=areas[k]
            for q in fields:
                x,y,w,h=q['box']
                assert l<=x<w<=r and t<=y<h<=b and q['value']>0
            page=Counter()
            for v in data:
                if f.t.tag(v,fields)!='out':continue
                x,y=v[:2]
                if not (l<=x<r and t<=y<b):page['other_certificate']+=1
                elif len(fields)==20 and y>=max(z['box'][3] for z in fields) and any(z['box'][0]<=x<z['box'][2] for z in fields):page['below_limit']+=1
                else:page['other']+=1
            assert sum(page.values())==rows['U'][k]['out']
            reasons.update(page)
            print('page',k,*(a+'='+f.totals({k:s[k]}) for a,s in rows.items()),dict(page))
        print('outside',dict(reasons))
        omit=set(read(7,'uncertain'))
        assert omit<=stream.keys()
        for a,r in rows.items():print('exclude_uncertain',a,f.totals({k:v for k,v in r.items() if k not in omit}))
    return rows

def sample(n,rows):
    groups={}
    for k,c in rows['B'].items():
        name='empty' if not c['A'] else 'gain' if rows['U'][k]['ok']>c['ok'] else 'rest'
        groups.setdefault(name,[]).append(k)
    return {(n,k,g) for g,keys in groups.items() for k in sorted(keys,key=lambda k:f.sha(f'973191bd:{n}:{k}'.encode()))[:2]}

def human(n,stream,ref,review):
    replacement=ref.copy()
    stats=Counter()
    overlap=[]
    for key,(number,k,group) in read(7,'sample').items():
        if number!=n:continue
        new=review[key]
        assert 0<len(new)<=20 and len(new)%2==0
        old={(q['row'],q['role']):q for q in ref[k]}
        replacement[k]=new
        for i,q in enumerate(new):
            assert (q['row'],q['role'])==(i//2,'YT'[i%2])
            a,b,c,d=q['box']
            assert 0<=a<c<=2350 and 0<=b<d
            if q['value'] is None:
                raise ValueError(f'{key} field {i+1} requires adjudication before replacement')
            assert q['value']>0
            prev=old.get((q['row'],q['role']))
            if not prev:continue
            stats['common']+=1
            stats['equal']+=int(prev['value']==q['value'])
            x,y,r,h=prev['box']
            inter=max(0,min(c,r)-max(a,x))*max(0,min(d,h)-max(b,y))
            overlap.append(inter/((c-a)*(d-b)+(r-x)*(h-y)-inter))
        stats['original']+=len(old)
        stats['reviewed']+=len(new)
    print('manual',n,dict(stats),'median IoU',statistics.median(overlap))
    for mode,r in calculate(stream,replacement).items():print('replaced',n,mode,f.totals(r))

if __name__=='__main__':
    print('columns',*f.cols)
    print('paired series from to pages plants gains losses delta_pp min_pp max_pp')
    selected=set()
    for n in (5,6,7):
        if n==7:
            if '--prior' in sys.argv: break
            checksum()
        stream=read(n,'output')
        if n==5:stream={k:v[1] for k,v in stream.items()}
        ref=read(n,'labels')
        rows=audit(n,stream,ref,{k:v[0] for k,v in read(n,'pages').items()})
        if n<7:
            selected.update(sample(n,rows))
            if '--review' in sys.argv:
                human(n,stream,ref,json.loads(Path(sys.argv[sys.argv.index('--review')+1]).read_text()))
    assert selected==set(map(tuple,read(7,'sample').values()))
    print('sample',len(selected))
