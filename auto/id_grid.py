"""Exploratory ordinal grid. One spatial occurrence per row even for equal heats."""
import statistics,json,sys
from pathlib import Path
from split_ids import analyze
def grid(d):
    rows=d['anchor'];ids=d['ids']
    for kind,head,col in d['trace']:
        if len(col)<3:continue
        pitch=[b[0]-a[0] for a,b in zip(col,col[1:])]
        if min(pitch)<18 or max(pitch)>1.35*min(pitch):continue
        mapped={};bad=False
        for i in sorted({r[4] for r in rows}):
            y=statistics.median(r[1] for r in rows if r[4]==i)
            cand=[j for j,(v,x,s) in enumerate(col) if abs(v-y)<=min(15,min(pitch)*.48)]
            if len(cand)==1:mapped[i]=cand[0]
            elif col[0][0]-15<=y<=col[-1][0]+15:bad=True
        if bad or len(mapped)<3 or len(set(mapped.values()))!=len(mapped) or len(mapped)<.75*len(set(r[4] for r in rows)):continue
        # Reject detections beyond the extent of the ID stream.
        found={str(j):dict(ids.get(str(i),{})) for i,j in mapped.items()}
        for j,(v,x,s) in enumerate(col):found.setdefault(str(j),{})[kind]=[s,x,v]
        return [r[:4]+[mapped[r[4]]] for r in rows if r[4] in mapped],found
    return rows,ids
if __name__=='__main__':
    data=json.loads((Path(__file__).parent/'fourth'/sys.argv[2]).read_text())
    print(json.dumps({k:grid(v) if v['anchor'] else analyze(Path(sys.argv[1])/(k+'.png'),v) for k,v in data.items()},ensure_ascii=False))
