"""Audit an additional annotation, without inferring reviewer identity or method."""
import json, statistics, sys
from pathlib import Path
from collections import Counter
from seventh_stats import read, calculate
from hidden_risk import risk

def totals(labels):
    out=Counter()
    for fields in labels.values():
        for role in 'YT':
            out.update(risk([z['value'] for z in sorted(fields,key=lambda z:z['row']) if z['role']==role]))
    return out

def iou(a,b):
    x,y,r,h=a
    l,t,u,v=b
    overlap=max(0,min(r,u)-max(x,l))*max(0,min(h,v)-max(y,t))
    return overlap/((r-x)*(h-y)+(u-l)*(v-t)-overlap)

def main(path):
    annotations=json.loads(path.read_text())
    sample=read(7,'sample')
    assert annotations.keys()==sample.keys()
    all_iou=[]
    counts=Counter()
    initial,updated=Counter(),Counter()
    for n in (5,6,7):
        ref=read(n,'labels')
        new=ref.copy()
        for key,(number,page,group) in sample.items():
            if number!=n:continue
            fields=annotations[key]
            assert len(fields)==len(ref[page]) and len(fields)>0
            new[page]=fields
            for z,q in zip(ref[page],fields):
                assert (q['role'],q['row'])==(z['role'],z['row'])
                assert q['value'] is not None and q['value']>0
                x,y,r,b=q['box']
                assert 0<=x<r<=2350 and 0<=y<b
                all_iou.append(iou(z['box'],q['box']))
                counts[group]+=1
                if z['value']!=q['value']:
                    print('difference',key,page,'row (1-based)',z['row']+1,z['role'],z['value'],q['value'])
                    counts[group+'_diff']+=1
        stream=read(n,'output')
        if n==5:stream={k:v[1] for k,v in stream.items()}
        old_rows=calculate(stream,ref)
        new_rows=calculate(stream,new)
        assert old_rows==new_rows
        print('unchanged',n,{a:sum(v['ok'] for v in rows.values()) for a,rows in new_rows.items()})
        initial.update(totals(ref))
        updated.update(totals(new))
    print('sample',len(sample),'fields',len(all_iou),dict(counts))
    print('median IoU',statistics.median(all_iou),'at least 0.5',sum(x>=.5 for x in all_iou),'at least 0.75',sum(x>=.75 for x in all_iou))
    print('original',dict(initial),'replacement',dict(updated))

if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'seventh'/'review.json')
