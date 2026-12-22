"""Conservative second pass over paired observations. No annotations or filenames."""
import re
import numpy as np
from detect import peaks
from hierarchy import refine

def candidates(im,ocr):
    w,h=im.size
    hits=[(round(v['x']*w),round(v['y']*h),v['text'].lower()) for v in ocr]
    vals=[]
    for x,y,s in hits:
        m=re.fullmatch(r'\D?(\d{3})(?:\s*[/|]\s*(\d{3}))?\D?',s)
        if m and 150<=int(m[1])<=999:vals.append((x,y,int(m[1]),bool(m[2])))
    vals.sort(key=lambda t:t[1])
    ink=np.asarray(im)<195
    for i,(x,y,a,m) in enumerate(vals):
        for xx,yy,b,n in vals[i+1:]:
            if yy-y>16:break
            gap=abs(x-xx)
            if not 65<=gap<=375 or a==b or max(a,b)>2.1*min(a,b):continue
            u,v=sorted([x,xx])
            if any(u<q<v and abs(z-y)<16 for q,z,_,_ in vals):continue
            anchors={}
            for c in (x,xx):
                tokens=[(z,s) for q,z,s in hits if abs(q-c)<.46*gap and 15<y-z<240 and len(s)<42]
                for z,s in tokens:
                    if re.search('т[еcс]к[уy]|текув|чести|техуч',s):anchors['Y']=c
                    if re.search('вре?мен|сопр|проч|^ности ',s) and 'теку' not in s and 'отнош' not in s:anchors['T']=c
                if any(re.match('пред[е.]',s) for z,s in tokens) and not any('проч' in s for z,s in tokens):anchors.setdefault('possible',c)
            if not (('T' in anchors and ('Y' in anchors or 'possible' in anchors)) or 'Y' in anchors and gap<130):continue
            yc=anchors.get('Y',anchors.get('possible'))
            if yc is None or anchors.get('T')==yc:continue
            tc=x+xx-yc
            if (a<b)!=(yc==x):continue
            cols={'Y':yc,'T':tc}
            mids=[];paired=0;slash=False
            for q,z,num,dbl in vals:
                if z<y or z>y+1100 or min(abs(q-c) for c in cols.values())>.32*gap:continue
                if mids and z-np.mean([r[0] for r in mids[-1]])>15:
                    if z-mids[-1][-1][0]>140:break
                    mids.append([])
                if not mids:mids.append([])
                mids[-1].append((z,q,dbl))
            rows=[]
            for g in mids:
                if len({min(cols,key=lambda k:abs(cols[k]-q)) for z,q,dbl in g})==2:paired+=1
                rows.append(round(np.median([z for z,q,dbl in g])))
                slash|=any(dbl for z,q,dbl in g)
            if ('T' not in anchors or 'Y' not in anchors and 'possible' not in anchors) and paired<2:continue
            pitch=round(np.median(np.diff(rows))) if len(rows)>1 else 34
            if pitch<18:continue
            if len(rows)==2 and pitch>65:
                between=ink[rows[0]+12:rows[1]-12,u-20:v+20].mean(axis=1)
                if (between>.70).sum()>3:continue
            if len(rows)>2 and max(np.diff(rows))>1.8*pitch:continue
            vs=peaks(ink[max(0,y-65):rows[-1]+12].mean(axis=0),.48)
            fields=[]
            for role,c in cols.items():
                l=max((t for t in vs if .22*gap<c-t<.86*gap),default=round(c-gap/2))
                r=min((t for t in vs if .22*gap<t-c<.86*gap),default=round(c+gap/2))
                l=max(0,l);r=min(w,r)
                hs=peaks(ink[:,l+5:r-5].mean(axis=1),.43)
                for j,z in enumerate(rows):
                    top=max((t for t in hs if .24*pitch<z-t<.81*pitch),default=round(z-pitch/2))
                    bottom=min((t for t in hs if .24*pitch<t-z<.81*pitch),default=round(z+pitch/2))
                    fields.append(dict(role=role,row=j,box=[l,top,r,bottom]))
            yield fields,slash,paired

def locate(im,ocr):
    orig,method=refine(im,ocr)
    if method in ('ratio','text+split') or len(orig)>2:return orig,method
    for fields,slash,paired in candidates(im,ocr):
        if orig and abs(orig[0]['box'][1]-fields[0]['box'][1])>120:continue
        if orig and not slash and paired==2 and fields[1]['box'][1]-fields[0]['box'][1]>65:continue
        if len(fields)>len(orig) and (not orig or slash or paired>=2):
            return fields,'paired' if not slash else 'paired+slash'
    return orig,method
