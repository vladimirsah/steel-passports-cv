"""Frozen V4. No reference labels. Positions in a page normalized to 2350 px."""
import re,sys,json,statistics
from pathlib import Path
from PIL import Image
from address3 import run
from prefix import markers,exclude_prefix

def canon(s):
    return re.sub(r'\s+','',s.upper())
def heading(s):
    s=s.lower().strip()
    if len(s)>26:return None
    if re.match(r'^(?:heat|cast|charge|schmelze|плавк\w*|номер плавки|№\s*плавки|炉号)(?:$|[ .:#№/-])',s) and not re.search('treat|temp|cond',s):return 'heat'
    if re.match(r'^(?:speci\w{2,5}|spacimen|sample|test|образ\w+|проб\w*|№\s*образ\w+)(?:$|[ .:#№/-])',s) and (re.search(r'no\b|nr\b|id\b|num|№|#',s) or s in ('specimen','sample')):return 'sample'
def identifiers(obs,hits,w,h):
    if not obs:return [],{},[]
    words=[(round(t['x']*w),round(t['y']*h),t['text']) for t in hits]
    rows=sorted(set(t[4] for t in obs))
    y={i:statistics.median(t[1] for t in obs if t[4]==i) for i in rows}
    left=min(t[0] for t in obs)
    # Retain row and position. Never merge repeated heats.
    ids={};trace=[];anchors=[]
    for kind in ('sample','heat'):
        options=[]
        for x,b,s in words:
            if heading(s)!=kind or not 8<min(y.values())-b<550:continue
            if min(abs(t[0]-x) for t in obs)<48:continue
            pool=[(v,u,canon(c)) for u,v,c in words if abs(u-x)<85 and max(b+10,min(y.values())-185)<v<max(y.values())+17 and
                  re.fullmatch(r'[A-ZА-Я0-9][A-ZА-Я0-9./-]{1,21}',canon(c)) and
                  sum(ch.isdigit() for ch in c)>=(3 if kind=='heat' else 2) and
                  min(abs(t[0]-u) for t in obs)>42]
            matched={}
            for i in rows:
                near=[p for p in pool if abs(y[i]-p[0])<=15]
                if len(near)==1 and sum(abs(y[j]-near[0][0])<=15 for j in rows)==1:matched[i]=near[0]
            if matched:options.append(((len(matched),-sum(abs(y[i]-m[0]) for i,m in matched.items()),b),matched,sorted(pool),s))
        if not options:continue
        _,matched,pool,s=max(options,key=lambda o:o[0])
        trace.append([kind,s,pool])
        for i,(v,u,c) in matched.items():ids.setdefault(str(i),{})[kind]=[c,u,v]
        # Only re-index from a unique dense ID column with evidence of a gap.
        if len(matched)<2 or len(matched)!=len(rows):continue
        col=[p for p in pool if matched[rows[0]][0]<=p[0]<=matched[rows[-1]][0]]
        if not len(rows)<len(col)<=2*len(rows) or len({p[2] for p in col})!=len(col):continue
        pitch=[b[0]-a[0] for a,b in zip(col,col[1:])]
        if min(pitch)>=18 and max(pitch)<=1.35*min(pitch):
            anchors.append({i:rows[0]+col.index(matched[i]) for i in rows})
    mapping=anchors[0] if anchors and all(a==anchors[0] for a in anchors) else {i:i for i in rows}
    return [t[:4]+[mapping[t[4]]] for t in obs],{str(mapping[int(i)]):v for i,v in ids.items()},trace
def evaluate(p,reader):
    old=run(p,reader)['v3']
    hits=json.loads(Path(str(p)+'.json').read_text())
    with Image.open(p) as im:w,h=im.size
    mark=markers(hits,w,h)
    filtered=exclude_prefix(old,mark)
    new,ids,trace=identifiers(filtered,hits,w,h)
    return dict(base=old,prefix=filtered,anchor=new,ids=ids,trace=trace,markers=mark)
if __name__=='__main__':
    folder=Path(sys.argv[1])
    for key in sys.argv[2:]:
        data=evaluate(folder/(key+'.png'),folder/'read')
        (folder/(key+'.v4')).write_text(json.dumps(data,ensure_ascii=False))
