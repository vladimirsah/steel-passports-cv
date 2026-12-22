"""Continue aligned groups of test results on a 2350 px page."""
from precision import scalar, read_value, lines, edges, paired_edges, prior, NUMBER
import re
import numpy as np
from decimal import Decimal
from detect import peaks

def tokens(ocr,w,h):
    for hit in ocr:
        s=hit['text'].strip()
        # Preserve offsets in merged blocks. Never repair digits inside a value.
        if len(re.findall(r'\d+[.,]\d+',s))>=2:
            s=re.sub(r'(?<=\d)[•·](?=\s|$)', ' ',s)
            s=re.sub(r'(?<!\S)[DO](?=[.,]\d)', ' ',s)
        if not re.fullmatch(r'[0-9.,\s]+',s):continue
        for m in re.finditer(r'(?<!\S)('+NUMBER+r')(?!\S)',s):
            x=hit['x']+hit['w']*((m.start()+m.end())/(2*len(s))-.5)
            yield round(x*w),round(hit['y']*h),scalar(m[0])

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
            if any(abs(p-tc)<gap*.4 and 'текуч' in s and not re.search('сопрот|прочност',s) and len(s)<25 for p,s in above):continue
            rows=[]
            for q,z,s in nums:
                if z<y or z>y+1150 or min(abs(q-u),abs(q-v))>gap*.42:continue
                if not rows or z-np.mean(rows[-1])>20:
                    if rows and z-max(rows[-1])>140:
                        if z-max(rows[-1])>400:break
                        aligned=[(p,Decimal(t)) for p,r,t in nums if abs(r-z)<=20]
                        if not any(abs(p-yc)<gap*.33 and abs(d-tc)<gap*.33 and m<n
                                   for p,m in aligned for d,n in aligned):break
                    rows.append([])
                rows[-1].append(z)
            mids=[round(np.median(g)) for g in rows]
            local=[d for d in np.diff(mids) if d<=140]
            step=round(np.median(local)) if local else (round(.6*gap) if len(mids)>1 else 40)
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
