"""Second freeze. English Y/T headers, paired units and grouped thousands."""
from address import *
from address import observations as first

def observations(im,hits):
    w,h=im.size
    words=[(round(z['x']*w),round(z['y']*h),z['text'].lower().strip()) for z in hits]
    ys=[(x,y) for x,y,s in words if len(s)<34 and re.search(r'[vyу]ield|^y\.?s\b|^r[eе][hl]|^rp0|^yld|y\.s\b',s)]
    ts=[(x,y) for x,y,s in words if len(s)<34 and re.search(r'tensile|^u?t\.?s\b|^rm|^tens\b|t\.s\b',s)]
    opts=[]
    for x,y in ys:
        for u,v in ts:
            g=abs(u-x)
            if not 42<=g<=650 or abs(y-v)>78:continue
            above=max(y,v)
            columns={'Y':x,'T':u}
            picks=[]
            for a,b,s in words:
                if not above+10<b<above+1450:continue
                role=min(columns,key=lambda k:abs(columns[k]-a))
                if abs(a-columns[role])>min(85,.45*g):continue
                m=re.fullmatch(r'(\d{2,6}(?:[.,]\d{1,3})?)(?:\s*[/|]\s*\d{2,6}(?:[.,]\d+)?)?\s*(?:ksi|mpa|psi|мпа)?',s)
                if m and float(m[1].replace(',','.'))>=20:picks.append([a,b,m[1],role])
            # Treat a repeated 3-digit tail in stress columns as thousands if
            # no metric or ksi header and at least one comma occurs.
            nearby=[s for a,b,s in words if min(abs(a-x),abs(a-u))<80 and -35<b-above<100]
            thousands=not any(re.search('mpa|ksi|мпа',s) for s in nearby) and any(re.fullmatch(r'\d{2,3},\d{3}',z[2]) for z in picks)
            rows=[]
            for t in sorted(picks,key=lambda z:z[1]):
                if not rows and t[1]-above>400:break
                if rows and t[1]-rows[-1][0][1]>460:break
                if not rows or t[1]-rows[-1][0][1]>15:rows.append([])
                s=t[2]
                t[2]=s[:-4]+s[-3:] if thousands and re.fullmatch(r'\d{2,3}[.,]\d{3}',s) else s.replace(',','.')
                rows[-1].append(t)
            pairs=sum(len({z[3] for z in row})==2 for row in rows)
            if pairs:opts.append((pairs,-abs(y-v),[z+[i] for i,row in enumerate(rows) for z in row if sum(t[3]==z[3] for t in row)==1]))
    return ('units',max(opts)[2]) if opts else first(im,hits)
if __name__=='__main__':
    cache=Path(sys.argv[1])
    for key in sys.argv[2:]:
        p=cache/(key+'.png')
        if not Path(str(p)+'.json').exists():subprocess.run([str(cache/'read'),str(p)],check=True)
        im=Image.open(p).convert('L')
        method,obs=observations(im,json.load(open(str(p)+'.json')))
        (cache/(key+'.v2')).write_text(json.dumps([method,obs,{m:assign(obs,m) for m in 'BUG'}]))
