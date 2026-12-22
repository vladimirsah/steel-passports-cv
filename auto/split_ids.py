"""Exploratory analysis after release. Approximate centers inside merged OCR boxes."""
import re,json,sys
from pathlib import Path
from PIL import Image
from identity import identifiers

def split(hits):
    for t in hits:
        s=t['text']
        if re.fullmatch(r'SAMP\s*LE',s,re.I):
            yield dict(t,text='SAMPLE')
            continue
        for match in re.finditer(r'[^\s|]+',s):
            a,b=match.span()
            yield dict(t,text=match.group(),x=t['x']+t['w']*((a+b)/2/len(s)-.5),w=t['w']*(b-a)/len(s))

def recover(hits,w,h):
    z=list(split(hits))
    words=[(round(t['x']*w),round(t['y']*h),t['text'].upper().replace('.','')) for t in z]
    candidates=[]
    for x,y,s in words:
        if s not in ('C11','YS'):continue
        for u,v,r in words:
            if abs(y-v)>18 or not 38<u-x<500 or r not in (('C12',) if s=='C11' else ('RM','TS')):continue
            if s=='C11' and not any(q=='REH' and x<a<u and y<b<y+350 for a,b,q in words):continue
            pairs=[]
            for a,b,q in sorted(words,key=lambda t:t[1]):
                if not (y+25<b<y+440 and abs(a-x)<min(48,(u-x)*.43) and q.isdigit() and 50<int(q)<4000):continue
                right=[(l,g,n) for l,g,n in words if abs(l-u)<min(48,(u-x)*.43) and abs(g-b)<14 and n.isdigit() and int(q)<=int(n)<4000]
                if len(right)==1:
                    l,g,n=right[0];j=len(pairs)//2
                    pairs.extend([[a,b,q,'Y',j],[l,g,n,'T',j]])
            if pairs:
                obs,ids,_=identifiers(pairs,z,w,h)
                if any('sample' in row for row in ids.values()):candidates.append((obs,ids))
    return max(candidates,key=lambda t:len(t[0]),default=([],{}))

def analyze(p,d):
    with Image.open(p) as im:w,h=im.size
    hits=json.loads(Path(str(p)+'.json').read_text())
    if not d['anchor']:return recover(hits,w,h)
    return d['anchor'],d['ids']

if __name__=='__main__':
    data=json.loads((Path(__file__).parent/'fourth/out.json').read_text())
    print(json.dumps({k:analyze(Path(sys.argv[1])/(k+'.png'),v) for k,v in data.items()},ensure_ascii=False))
