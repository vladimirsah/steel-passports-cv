"""Refine grouped tensile columns by condition. Coordinates refer to a 2350 px raster."""
import re
import numpy as np
from detect import locate as baseline,peaks

def choice(im,ocr,l,r,t,b):
    # Seek the names of two conditions below a common property heading.
    W,H=im.size
    target=[];other=[]
    for h in ocr:
        x,y=round(h['x']*W),round(h['y']*H)
        if not (l<x<r and t-105<y<t):continue
        s=h['text'].lower()
        if re.search('прокатк|состояни',s):target.append((x,y))
        if re.search('нагрев|печн',s):other.append((x,y))
    for x,y in target:
        for xx,yy in other:
            gap=abs(x-xx)
            if abs(y-yy)>36 or gap<.26*(r-l):continue
            u,v=sorted([x,xx])
            roi=np.asarray(im)[min(y,yy):b,u:v]<195
            divs=peaks(roi.mean(axis=0),.55)
            middle=[u+d for d in divs if .20*gap<d<.80*gap]
            if not middle:continue
            m=min(middle,key=lambda j:abs(j-(x+xx)/2))
            return (l,m) if x<xx else (m,r)

def locate(im,ocr):
    fields,method=baseline(im,ocr)
    if not fields:return fields,method
    proposed={}
    for role in ['T','Y']:
        group=[f['box'] for f in fields if f['role']==role]
        l,t,r,_=group[0]
        proposed[role]=choice(im,ocr,l,r,t,group[-1][3])
    if all(proposed.values()):
        for f in fields:
            l,r=proposed[f['role']]
            f['box'][0]=l;f['box'][2]=r
        return fields,method+'+split'
    return fields,method

def local_pairs(im,ocr):
    # Reconstruct a local header from split words and their relative positions.
    W,H=im.size
    hits=[(round(h['x']*W),round(h['y']*H),h['text'].lower()) for h in ocr]
    for x,y,s in hits:
        if not re.search('те[кх]уч|предел нмуч|^предел$',s):continue
        ratios=[(xx,yy,t) for xx,yy,t in hits if 'отношен' in t and abs(yy-y)<55 and abs(xx-x)<185 and 'соотнош' not in t]
        mates=[(xx,yy) for xx,yy,t in hits if 78<=abs(xx-x)<380 and abs(yy-y)<120 and re.search('^врем|^сопр',t)]
        if ratios:
            a,b,text=ratios[0]
            cand=[(xx,yy) for xx,yy in mates if 170<xx-x<335 and abs(yy-y)<52]
            if cand:xx,yy=min(cand,key=lambda j:abs(j[1]-y))
            elif 'врем' in text and 'предел' in text and a-x>75:xx,yy=2*a-x,b
            else:continue
            yield x,xx,max(y,yy),(xx-x)/2,'ratio'
        elif mates:
            xx,yy=min(mates,key=lambda j:abs(j[1]-y))
            if s=='предел' and abs(yy-y)>32:continue
            yield x,xx,max(y,yy),abs(xx-x),'stacked'

def refine(im,ocr):
    original,method=locate(im,ocr)
    if method.endswith('+split'):return original,method
    W,H=im.size
    for x,xx,y,d,kind in local_pairs(im,ocr):
        if original and kind!='ratio':continue
        if original and abs(original[0]['box'][1]-y)>160:continue
        ink=np.asarray(im)<195
        bounds={}
        for role,c in [('Y',x),('T',xx)]:
            if kind=='ratio':l,r=round(c-d/2),round(c+d/2)
            else:
                vs=peaks(ink[y-15:y+65].mean(axis=0),.48)
                l=max((i for i in vs if c-.84*d<i<c-.24*d),default=round(c-d/2))
                r=min((i for i in vs if c+.24*d<i<c+.84*d),default=round(c+d/2))
            bounds[role]=(max(0,l),min(W,r))
        hits=sorted((round(h['y']*H),role) for role,(l,r) in bounds.items() for h in ocr if l<h['x']*W<r and y+22<h['y']*H<y+445 and re.fullmatch('[0-9]{3}',h['text']))
        rows=[]
        for z,role in hits:
            if not rows or z-np.mean([a for a,_ in rows[-1]])>14:
                if z-(rows[-1][-1][0] if rows else y)>(60 if rows else 160):break
                rows.append([])
            rows[-1].append((z,role))
        if not any(len(set(v for _,v in g))==2 for g in rows):continue
        mids=[round(np.mean([z for z,_ in g])) for g in rows]
        pitch=np.median(np.diff(mids)) if len(rows)>1 else 32
        out=[]
        for role,(l,r) in bounds.items():
            hs=peaks(ink[:,l+6:r-6].mean(axis=1),.43)
            for i,z in enumerate(mids):
                t=max((v for v in hs if 7<z-v<35),default=round(z-pitch/2))
                b=min((v for v in hs if 7<v-z<35),default=round(z+pitch/2))
                out.append(dict(row=i,role=role,box=[l,t,r,b]))
        return out,kind
    return original,method
