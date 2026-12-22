"""Find pairs of tensile test fields from pixels and OCR tokens. No access to annotations."""
from pathlib import Path
import json,re,sys
import numpy as np
from PIL import Image
def anchors(hits):
    for x,y,t in hits:
        if 'текуч' not in t:continue
        mates=[(abs(yy-y),xx,yy) for xx,yy,s in hits if 110<abs(xx-x)<380 and abs(y-yy)<55 and re.search('сопрот|временн|предел прочн',s)]
        if mates:
            _,xx,yy=min(mates)
            if len(t)>38:x=xx+200
            return dict(Y=x,T=xx),max(y,yy),'text'
    for x,y,t in hits:
        if 'механическ' not in t:continue
        units=sorted((xx,yy) for xx,yy,s in hits if y+15<yy<y+145 and re.search('/[мm][мm]',s))
        for (u,r),(v,s) in zip(units,units[1:]):
            if 140<v-u<335 and abs(r-s)<25:return dict(T=u,Y=v),max(r,s),'units'
    return None
def peaks(profile,threshold):
    ix=np.flatnonzero(profile>=threshold)
    return [int(np.median(t)) for t in np.split(ix,np.where(np.diff(ix)>3)[0]+1) if t.size]
def locate(im,ocr):
    W,H=im.size
    hits=[(round(h['x']*W),round(h['y']*H),h['text'].lower()) for h in ocr]
    anchor=anchors(hits)
    if not anchor:return [],'abstain'
    cols,y,method=anchor
    left,right=sorted(cols.values());gap=right-left
    ink=np.asarray(im)<195
    vs=peaks(ink[y-24:y+57].mean(axis=0),.55)
    bounds={}
    for role,x in cols.items():
        l=max((i for i in vs if x-.86*gap<i<x-.23*gap),default=round(x-.5*gap))
        r=min((i for i in vs if x+.23*gap<i<x+.86*gap),default=round(x+.5*gap))
        bounds[role]=(l,r)
    candidates=sorted(yy for x,yy,t in hits if y+25<yy<y+445 and re.fullmatch(r'\D?\d{3}\D?',t) and any(l<x<r for l,r in bounds.values()))
    lines=[]
    for z in candidates:
        if not lines or z-np.mean(lines[-1])>15:lines.append([z])
        else:lines[-1].append(z)
    mids=[round(np.median(g)) for g in lines]
    if not mids or mids[0]-y>155:return [],method
    rows=[mids[0]]
    for z in mids[1:]:
        if z-rows[-1]>64:break
        rows.append(z)
    pitch=np.median(np.diff(rows)) if len(rows)>1 else 40
    out=[]
    for role,(l,r) in bounds.items():
        hs=peaks(ink[:,l+6:r-6].mean(axis=1),.43)
        for i,z in enumerate(rows):
            top=max((t for t in hs if z-35<t<z-7),default=round(z-pitch/2))
            bottom=min((t for t in hs if z+7<t<z+35),default=round(z+pitch/2))
            out.append(dict(row=i,role=role,box=[l,top,r,bottom]))
    return out,method
if __name__=='__main__':
    img=Path(sys.argv[1])
    print(json.dumps(locate(Image.open(img).convert('L'),json.load(open(str(img)+'.json')))))
