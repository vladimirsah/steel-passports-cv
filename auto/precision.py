"""Decimal-aware reading and reconstruction of field edges for paired values."""
import re
from decimal import Decimal
import numpy as np
from detect import peaks
from adaptive import locate as prior

NUMBER=r'[0-9]{3}(?:[.,][0-9]{1,3})?'
def scalar(s):
    if re.fullmatch(NUMBER,s.strip()):
        return format(Decimal(s.strip().replace(',','.')),'f')

def tokens(ocr,w,h):
    for hit in ocr:
        s=hit['text'].strip()
        if not re.fullmatch(r'[0-9.,\s]+',s):continue
        for m in re.finditer(r'(?<!\S)('+NUMBER+r')(?!\S)',s):
            x=hit['x']+hit['w']*((m.start()+m.end())/(2*len(s))-.5)
            yield round(x*w),round(hit['y']*h),scalar(m[0])

def read_value(box,parts):
    l,t,r,b=box
    a=[s for x,y,s in parts if l<=x<r and t<=y<b]
    return a[0] if len(a)==1 else None

def lines(ink,y0,y1,lo,hi,threshold):
    # Allow a small shear in a vertical stroke. Return coordinates at mid-height.
    y0=max(0,y0);y1=min(len(ink),y1);lo=max(0,lo);hi=min(ink.shape[1],hi)
    if y1<=y0 or hi<=lo:return []
    yy=np.arange(y0,y1)
    profiles=[]
    for slope in np.arange(-.06,.061,.01):
        x=np.arange(lo,hi)[None,:]+np.rint((yy[:,None]-yy.mean())*slope).astype(int)
        profiles.append(ink[yy[:,None],np.clip(x,0,ink.shape[1]-1)].mean(axis=0))
    return [lo+j for j in peaks(np.max(profiles,axis=0),threshold)]

def edges(ink,x,gap,vs,span=.8,minimum=.29):
    a=max((i for i in vs if minimum*gap<x-i<span*gap),default=round(x-gap/2))
    b=min((i for i in vs if minimum*gap<i-x<span*gap),default=round(x+gap/2))
    return max(0,a),min(b,ink.shape[1])

def paired_edges(ink,ocr,fields):
    h,w=ink.shape
    pairs=[(round(v['x']*w),round(v['y']*h)) for v in ocr if re.fullmatch(r'\d{3}\s*/\s*\d{3}',v['text'].strip())]
    centers={}
    for role in 'YT':
        group=[f['box'] for f in fields if f['role']==role]
        near=[(x,y) for x,y in pairs if any(l<=x<r and t<=y<b for l,t,r,b in group)]
        if len(near)<2:return
        centers[role]=int(np.median([x for x,y in near]))
    u,v=sorted(centers.values());gap=v-u
    if not 65<=gap<=375:return
    top=min(f['box'][1] for f in fields);bottom=max(f['box'][3] for f in fields)
    vs=lines(ink,top-125,bottom,u-gap,v+gap,.72)
    for f in fields:
        l,t,r,b=f['box'];x=centers[f['role']]
        a,c=edges(ink,x,gap,vs)
        if c-a>.65*gap and (r-l<.79*gap or r-l>1.21*gap or a in vs and c in vs):
            # Re-estimate horizontal dividers across the new span.
            hs=peaks(ink[:,a+4:c-4].mean(axis=1),.68)
            margin=max(4,round((b-t)*.58))
            t=min((z for z in hs if abs(z-t)<margin),key=lambda z:abs(z-t),default=t)
            b=min((z for z in hs if abs(z-b)<margin),key=lambda z:abs(z-b),default=b)
            if b-t>=14:f['box']=[a,t,c,b]

def decimal_fields(ink,ocr):
    h,w=ink.shape
    nums=sorted([(x,y,s) for x,y,s in tokens(ocr,w,h) if '.' in s and 150<=Decimal(s)<1000],key=lambda z:(z[1],z[0]))
    hits=[(round(v['x']*w),round(v['y']*h),v['text'].lower()) for v in ocr]
    for i,(x,y,a) in enumerate(nums):
        for xx,yy,b in nums[i+1:]:
            if yy-y>20:break
            gap=abs(x-xx)
            if not 60<=gap<=340 or a==b:continue
            u,v=sorted([x,xx])
            above=[(p,s) for p,q,s in hits if y-320<q<y-25 and u-260<p<v+260]
            if not any(re.search('механич|текуч|сопрот|прочност',s) for p,s in above):continue
            yc=x if Decimal(a)<Decimal(b) else xx
            tc=x+xx-yc
            if any(abs(p-tc)<gap*.4 and 'текуч' in s and len(s)<25 for p,s in above):continue
            rows=[]
            for q,z,s in nums:
                if z<y or z>y+1150 or min(abs(q-u),abs(q-v))>gap*.42:continue
                if not rows or z-np.mean(rows[-1])>20:
                    if rows and z-max(rows[-1])>140:break
                    rows.append([])
                rows[-1].append(z)
            mids=[round(np.median(g)) for g in rows]
            step=round(np.median(np.diff(mids))) if len(mids)>1 else 40
            vs=lines(ink,y-180,y-22,u-gap,v+gap,.48)
            out=[]
            for role,c in [('Y',yc),('T',tc)]:
                l,r=edges(ink,c,gap,vs,.83,.17)
                hs=peaks(ink[:,l+4:r-4].mean(axis=1),.6)
                for j,z in enumerate(mids):
                    top=max((t for t in hs if .25*step<z-t<.8*step),default=round(z-step/2))
                    bot=min((t for t in hs if .25*step<t-z<.8*step),default=round(z+step/2))
                    out.append(dict(role=role,row=j,box=[l,top,r,bot]))
            return out
    return []

def locate(im,ocr):
    fields,method=prior(im,ocr)
    if not fields:
        dec=decimal_fields(np.asarray(im)<195,ocr)
        if dec:return dec,'decimal'
    elif method=='paired+slash':
        paired_edges(np.asarray(im)<195,ocr,fields)
    return fields,method
