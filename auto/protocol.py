"""Read tensile-test records from full page OCR, separately from mill certificates."""
from continuation import tokens
import re

def extract(hits,w,h):
    words=[(round(t['x']*w),round(t['y']*h),t['text'].lower().strip()) for t in hits]
    nums=[p for p in tokens(hits,w,h) if '.' in p[2]]
    # Group vertical property lists by tensile label. Match a nearby proof
    # or upper yield label in the same list, never the lower yield line.
    groups=[]
    for x,y,label in sorted(words):
        if 'zugfestigkeit' not in label:continue
        above=[(y-b,a,b,s) for a,b,s in words if abs(a-x)<145 and 12<y-b<95
               and re.search('[oö]bere streck|dehngrenze',s)]
        if not above:
            groups.append([None,None])
            continue
        _,u,v,s=min(above)
        def right(a,b):
            vals=[t for p,q,t in nums if 40<p-a<370 and abs(q-b)<=10]
            return vals[0] if len(vals)==1 else None
        groups.append([right(u,v),right(x,y)])
    if groups:return groups
    # Horizontal machine printout. Require numbered tests to skip summaries.
    for x,y,s in words:
        if s!='reh':continue
        rm=[p for p,q,t in words if t=='rm' and abs(q-y)<20 and p>x]
        ids=[p for p,q,t in words if t=='testno' and abs(q-y)<20 and p<x]
        if len(rm)!=1 or len(ids)!=1:continue
        for z in sorted(q for p,q,t in words if abs(p-ids[0])<60 and y<q<y+750 and t.isdigit()):
            def below(a):
                vals=[t for p,q,t in nums if abs(p-a)<60 and abs(q-z)<18]
                return vals[0] if len(vals)==1 else None
            groups.append([below(x),below(rm[0])])
    return groups

def mill(hits):
    """Return original units, row pairs and missing-column crops at width 2350."""
    words=[(round(t['x']*2350),round(t['y']*3042),t['text'].lower().strip()) for t in hits]
    def positions(label):return [(x,y) for x,y,s in words if s==label]
    if positions('yield strength') and positions('tensile strength'):
        result=[]
        for x,y in [positions('yield strength')[0],positions('tensile strength')[0]]:
            matches=[s.split()[0].replace(',','.') for p,q,s in words if p>x and abs(q-y)<14
                     and re.fullmatch(r'\d{3}[.,]\d+\s+m[pр]a',s)]
            result.append(matches[0] if len(matches)==1 else None)
        return 'MPa',[result],[]
    if not positions('yield') or not positions('tensile'):return None,[],[]
    x,y=positions('yield')[0];u,v=positions('tensile')[0]
    if not 55<u-x<330 or abs(v-y)>12:return None,[],[]
    if not all(any(abs(a-p)<28 and 10<b-y<45 for a,b in positions('ksi')) for p in (x,u)):return None,[],[]
    numbers=[(p,q,s.replace(',','.')) for p,q,s in words if re.fullmatch(r'\d{2,3}[.,]\d+',s)
             and 40<q-y<550 and min(abs(p-x),abs(p-u))<.38*(u-x)]
    rows=[]
    for q in sorted(q for p,q,s in numbers):
        if rows and q-rows[-1]>55:break
        if not rows or q-rows[-1]>13:rows.append(q)
    result=[[next((s for p,q,s in numbers if abs(p-a)<.38*(u-x) and abs(q-z)<14),None)
             for a in (x,u)] for z in rows]
    crops=[]
    for i,c in enumerate((x,u)):
        if any(r[i] is None for r in result):
            half=(u-x)//2
            crops.append((i,[c-half,rows[0]-26,c+half,rows[-1]+26]))
    return 'ksi',result,crops

def fill(values,index,hits):
    parts=[t['text'].replace(',','.') for t in sorted(hits,key=lambda a:a['y'])
           if re.fullmatch(r'\d{2,3}[.,]\d+',t['text'])]
    if len(parts)==len(values) and all(r[index] in (None,s) for r,s in zip(values,parts)):
        for r,s in zip(values,parts):r[index]=s

def retry(rows,new):
    if len(new)!=len(rows):return
    for r,p in zip(rows,new):
        if any(a and a==b for a,b in zip(r,p)):
            for j in range(2):
                if not r[j]:r[j]=p[j]
