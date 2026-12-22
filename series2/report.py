"""Recompute the second study using only the archived images, labels and predictions."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys,json,csv
from generate import layout,root
sys.path.insert(0,str(root.parent))
from readings import number,load,guard
def assess(n,k):
    key=f'{n:04}_{k}'
    xs,y0,step=layout(n)
    v=load(root/'vision'/(key+'.json'))
    y=load(root/'images'/f'{n:04}.json')
    a=[0]*12
    b=[number(t[0]['text']) if len(t)==1 else 0 for t in v['cells']]
    for hit in v['page']:
        x=700*hit['x'];dy=620*hit['y']-y0
        i=round(dy/step)
        if i in range(6) and abs(dy-step*i)<min(29,step/2):
            for j,c in enumerate(xs):
                if abs(x-c)<100:a[2*i+j]=number(hit['text'])
    flags=[]
    img=np.array(Image.open(root/'images'/(key+'.png')))
    for j in range(12):
        x=xs[j%2];z=y0+step*(j//2)
        margin=img[z-24:z+24,x-65:x+65][:,np.r_[0:30,100:130]]
        flags.append(int(np.mean(margin<128)>.02))
    s=[p if p==q else 0 for p,q in zip(a,b)]
    l=[p if p==q or not q else q if not p else 0 for p,q in zip(a,b)]
    sel=[u if f else w for u,w,f in zip(s,l,flags)]
    m=dict(page=a,crop=b,soft=guard(l),strict=guard(s),globalflag=guard(s if any(flags) else l),
           stamp=guard(s if k==5 else l),local=sel,full=guard(sel))
    if n<10:
        try:
            ans=json.loads(load(root/'raw'/(key+'.json'))['response'])
            assert len(ans)==6 and all(len(row)==2 and all(type(x)==int for x in row) for row in ans)
            q=sum(ans,[])
        except (ValueError,TypeError,AssertionError):
            print('Invalid response',key);q=[0]*12
        m['qwen']=q;m['qorder']=guard(q);m['qcheck']=guard([x if x in (p,r) else 0 for x,p,r in zip(q,a,b)])
    return [dict(n=n,k=k,j=j,truth=y[j],flag=flags[j],**{t:arr[j] for t,arr in m.items()}) for j in range(12)]
def main():
    rows=[r for n in range(100) for k in range(6) for r in assess(n,k)]
    with (root/'paired.csv').open('w') as f:
        out=csv.DictWriter(f,fieldnames=rows[0]);out.writeheader();out.writerows(rows)
    def metric(m):
        a=np.array([r[m] for r in rows if m in r]).reshape(-1,6,12)
        y=np.array([r['truth'] for r in rows if m in r]).reshape(a.shape)
        return np.stack([(a==y),(a!=y)&(a!=0),(a==0)],axis=-1).astype(int)
    rng=np.random.default_rng(42)
    idx=rng.integers(0,100,(10000,100))
    for m in list(rows[0])[5:]:
        a=metric(m)
        print(m,a.sum((0,1,2)),'by mode',a.sum((0,2)).tolist(),'forms',[a[i::3].sum((0,1,2)).tolist() for i in range(3)])
        if len(a)==100:
            delta=(metric('full')-a).sum((1,2))
            print('full minus',m,delta.sum(0),np.percentile(delta[idx].sum(1),[2.5,97.5],axis=0).tolist())
    print('flags by mode',np.array([r['flag'] for r in rows]).reshape(-1,6,12).sum((0,2)))
    print('different from stamp',sum(r['full']!=r['stamp'] for r in rows))
    print('qwen errors per document',metric('qwen').sum((1,2))[:,1])
    print('median Qwen seconds',np.median([load(p)['wall'] for p in (root/'raw').glob('*.json')]))
if __name__=='__main__':main()
