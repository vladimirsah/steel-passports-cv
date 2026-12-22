"""Exploratory checks after unlocking. No modification of original reference fields."""
import io, contextlib, copy, statistics
with contextlib.redirect_stdout(io.StringIO()):
    import fifth_stats as f
from address import assign
data=f.data
print('same outputs',sum(a==b for a,b in data.values()),len(data))
print('margin version mode',*f.cols)
for m in (-5,0,5):
    refs=copy.deepcopy(f.ref)
    for fields in refs.values():
        for z in fields:
            l,y,r,h=z['box']
            z['box']=[l-m,y-m,r+m,h+m]
    for i in [0,1]:
        for mode in 'BUG':
            rows={k:f.metrics(data[k][i],v,mode) for k,v in refs.items()}
            print(m,4+i,mode,f.totals(rows))
            if m==0 and i==1:
                grouped={}
                for k,v in rows.items():
                    p=f.pages[k][0]
                    grouped.setdefault(p,[]).append(v)
                rates=[sum(v['ok'] for v in group)/sum(v['N'] for v in group) for group in grouped.values()]
                print('plant macro',mode,round(statistics.mean(rates)*100,3))
                print('median plant',mode,round(statistics.median(rates)*100,3))
print('audit 5B to 5U: page, role, source, B, U, value, hidden (rows from 1)')
for k,(a,b) in data.items():
    for x,y in zip(assign(b,'B'),assign(b,'U')):
        tag=f.t.tag(x,f.ref[k])
        if tag in ('wrong','hidden'):
            origin,=[v for v in f.ref[k] if v['box'][0]<=x[0]<v['box'][2] and v['box'][1]<=x[1]<v['box'][3]]
            print(k,x[3],origin['row']+1,x[4]+1,y[4]+1,x[2],tag=='hidden')
