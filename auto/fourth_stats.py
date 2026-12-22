"""Recompute all four experiments, validating the frozen version before post-hoc analyses."""
import io,contextlib,json,hashlib
from collections import Counter
from pathlib import Path
from identity import canon
from address import assign
with contextlib.redirect_stdout(io.StringIO()):
    import third_stats as t
b=Path(__file__).parent/'fourth'
def load(s):return json.loads((b/(s+'.json')).read_text())
def sha(x):return hashlib.sha256(x).hexdigest()
for f in ['labels','frozen']:
    for line in (b/(f+'.sha256')).read_text().splitlines():
        h,k=line.split()
        assert sha(((b if f=='labels' else b.parent)/k).read_bytes())==h
data=load('out');L=load('labels');I=load('ids');P=load('plants');post=load('post')
hashes={k:h for k,r,h,d in (line.split() for line in (b/'sealed').read_text().splitlines())}
assert set(data)==set(L)==set(I)==set(P)==set(post)
assert {k.split('-')[0] for k in L}==set(load('sources'))
for k,d in data.items():
    assert sha(json.dumps(d,ensure_ascii=False).encode())==hashes[k]
    assert set(I[k])=={str(f['row']) for f in L[k]}
cols='pages blank useful N answers correct substitute hidden outside digit both out heat_n heat_a heat_ok heat_pair sample_n sample_a sample_ok sample_pair allIDs_pair'.split()
print('group policy',*cols)
def report(group,ref,out,policy='G',ids=None,subset=None):
    total=Counter()
    for k in subset if subset is not None else ref:
        refs=ref[k]; obs,nums=out[k]
        ans=assign(obs,policy)
        valid={(f['role'],f['row']) for f in refs if f['value']}
        assert len({tuple(z[3:]) for z in ans})==len(ans)
        c=Counter(pages=1,blank=int(not ans),N=len(valid),answers=len(ans))
        good=set()
        for z in ans:
            m=t.tag(z,refs)
            if m=='ok':good.add(tuple(z[3:]));c['correct']+=1
            elif m in ('wrong','hidden'):
                c['substitute' if tuple(z[3:]) in valid else 'outside']+=1
                c['hidden']+=int(m=='hidden')
            else:c[m]+=1
        c['useful']=int(bool(good))
        if ids is not None:
            for j in set(nums)|set(ids[k]):
                r=ids[k].get(j,{});p=nums.get(j,{})
                pair=all((v,int(j)) in good for v in 'YT')
                ok=set()
                for kind in ('heat','sample'):
                    c[kind+'_n']+=int(kind in r)
                    c[kind+'_a']+=int(kind in p)
                    if kind in p and kind in r and canon(p[kind][0])==canon(r[kind]):
                        ok.add(kind);c[kind+'_ok']+=1;c[kind+'_pair']+=int(pair)
                c['allIDs_pair']+=int(bool(r) and pair and ok==set(r) and set(p)==set(r))
        assert c['answers']==sum(c[x] for x in 'correct substitute outside digit both out'.split())
        total+=c
    print(group,policy,*[total[x] for x in cols])
    return total
for group,ref,raw in [('second',t.z,json.loads((b.parent/'blind/second.json').read_text())),('third',t.new,t.obs)]:
    o={k:(v[1] if group=='second' else v['v3'],{}) for k,v in raw.items()}
    for mode in 'BUG':report(group,ref,o,mode)
    assert all(assign(v[0],'G')==assign(v[0],'U') for v in o.values())
prev=load('prev')
for k,d in prev.items():assert d['base']==t.obs[k]['v3']
for mode in ['base','prefix','anchor']:
    out={k:(d[mode],{}) for k,d in prev.items()}
    report('third_'+mode,t.new,out)
ind=load('independent')
def keyed(rows):return {(f['role'],f['row']):f for f in rows}
for k,vs in ind.items():
    old=keyed(t.new[k]);assert old.keys()==keyed(vs).keys()
    print('agreement',k,sum(t.num(v['value'])==t.num(old[(v['role'],v['row'])]['value']) for v in vs),len(vs))
audit={**t.new,**ind}
# Duplicate of heat 190354, earlier occurrence on 20-82 retained.
assert [f['value'] for f in audit['20-83'][-2:]]==[42079,74700]
audit['20-83']=audit['20-83'][:-2]
for mode in ['base','prefix']:
    out={k:(d[mode],{}) for k,d in prev.items()}
    for tag,subset in [('recheck',list(audit)),('strict',[k for k in audit if k not in ('24-7','24-9','24-16')])]:
        report(tag+'_'+mode,audit,out,subset=subset)
for mode in ('base','prefix','anchor','post'):
    out=post if mode=='post' else {k:(d[mode],d['ids'] if mode=='anchor' else {}) for k,d in data.items()}
    for pol in 'BUG':report('fourth_'+mode,L,out,pol,I if pol=='G' and mode in ('anchor','post') else None)
    if mode=='anchor':
        for p in sorted(set(P.values())):report(p.replace(' ','_'),L,out,ids=I,subset=[k for k in P if P[k]==p])
        for k in L:report(k,L,out,ids=I,subset=[k])
print('changed by prefix',sum(d['prefix']!=d['base'] for d in data.values()))
print('changed by ID grid',sum(d['anchor']!=d['prefix'] for d in data.values()))
from id_grid import grid
for name,ds,dest,ref in [('third',prev,'gridprev',t.new),('fourth',data,'grid',L)]:
    result=load(dest)
    for k,d in ds.items():
        if d['anchor']:assert list(grid(d))==result[k]
    report(name+'_grid',ref,result,ids=I if name=='fourth' else None)
    if name=='fourth':
        for k in L:
            if post[k]!=result[k]:report('grid_'+k,L,result,ids=I,subset=[k])
last=load('final')
report('third_guard',t.new,load('finalprev'))
report('fourth_guard',L,last,ids=I)
for p in sorted(set(P.values())):report('guard_'+p.replace(' ','_'),L,last,ids=I,subset=[k for k in P if P[k]==p])
for k in L:report('guard_'+k,L,last,ids=I,subset=[k])
# Post-hoc diagnostic. The heat may be identical in an adjacent row.
for phase,result in [('locked',{k:(v['anchor'],v['ids']) for k,v in data.items()}),('guard',last)]:
    for margin in [0,-5,5]:
        counts=Counter()
        for k,(obs,nums) in result.items():
            for j,row in nums.items():
                if 'heat' not in row:continue
                n,x,y=row['heat']
                if I[k].get(j,{}).get('heat')!=n:continue
                source=[str(f['row']) for f in L[k] if f['role']=='Y' and f['box'][1]-margin<=y<f['box'][3]+margin]
                if len(source)!=1:counts['ambiguous']+=1
                elif source==[j]:counts['same']+=1
                elif I[k][source[0]]['heat']==n:counts['hidden']+=1
                else:counts['different']+=1
        print('heat_origin',phase,margin,*(counts[f] for f in ('same','hidden','ambiguous','different')))
for m in 'BG':report('locked_third',t.load('labels'),{k:(v['base'],{}) for k,v in prev.items()},m)
report('third_v2',t.new,{k:(v['v2'],{}) for k,v in t.obs.items()})
