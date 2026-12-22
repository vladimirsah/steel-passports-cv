"""One observation stream, three address policies. No reference data."""
import re,sys,json,statistics,subprocess
from pathlib import Path
from PIL import Image
from continuation import locate,tokens

def observations(im,hits):
    w,h=im.size
    fields,method=locate(im,hits)
    nums=list(tokens(hits,w,h))
    out=[]
    for f in fields:
        l,t,r,b=f['box']
        a=[(x,y,v) for x,y,v in nums if l<=x<r and t<=y<b]
        if len(a)==1:out.append([*a[0],f['role'],f['row']])
    if out:return method,out
    # Fallback for named Y/T headings in Russian and English.
    words=[(round(z['x']*w),round(z['y']*h),z['text'].lower().strip()) for z in hits]
    ys=[(x,y) for x,y,s in words if len(s)<32 and re.search(r'текуч|yield|^y\.?s\b|^r[eе]h|^rp0|^yld',s)]
    ts=[(x,y) for x,y,s in words if len(s)<32 and re.search(r'сопрот|прочност|tensile|^u?ts\b|^rm\b|^tens\b',s)]
    opts=[]
    for x,y in ys:
        for u,v in ts:
            g=abs(u-x)
            if not 42<=g<=650 or abs(y-v)>78:continue
            above=max(y,v)
            columns={'Y':x,'T':u}
            picks=[]
            for a,b,s in words:
                if not above+12<b<above+950:continue
                role=min(columns,key=lambda k:abs(columns[k]-a))
                if abs(a-columns[role])>min(83,.43*g):continue
                m=re.fullmatch(r'(\d{2,6}(?:[.,]\d{1,3})?)\s*(?:ksi|mpa|psi|мпа)?',s)
                if m and float(m[1].replace(',','.'))>=20:picks.append([a,b,m[1].replace(',','.'),role])
            rows=[]
            for t in sorted(picks,key=lambda z:z[1]):
                if not rows and t[1]-above>300:break
                if rows and t[1]-rows[-1][0][1]>150:break
                if not rows or t[1]-rows[-1][0][1]>15:rows.append([])
                rows[-1].append(t)
            pairs=sum(len({z[3] for z in row})==2 for row in rows)
            if pairs:
                opts.append((pairs,-abs(y-v),[z+[i] for i,row in enumerate(rows) for z in row if sum(t[3]==z[3] for t in row)==1]))
    return ('headers',max(opts)[2]) if opts else ('none',[])

def assign(obs,policy):
    # B: compact each column. G: reuse geometry slots. U: union of occupied slots.
    occupied=sorted(set(t[4] for t in obs))
    out=[]
    for role in 'YT':
        col=sorted([t for t in obs if t[3]==role],key=lambda t:t[4])
        for j,t in enumerate(col):
            out.append(t[:4]+[{'B':j,'G':t[4],'U':occupied.index(t[4])}[policy]])
    return out

if __name__=='__main__':
    cache=Path(sys.argv[1])
    for key in sys.argv[2:]:
        p=cache/(key+'.png')
        if not Path(str(p)+'.json').exists():subprocess.run([str(cache/'read'),str(p)],check=True)
        im=Image.open(p).convert('L')
        method,obs=observations(im,json.load(open(str(p)+'.json')))
        (cache/(key+'.out')).write_text(json.dumps([method,obs,{m:assign(obs,m) for m in 'BUG'}]))
