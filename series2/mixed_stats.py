from report import assess,root,csv,np
rows=[r for n in range(100,160) for r in assess(n,6)]
with (root/'mixed'/'paired.csv').open('w') as f:
    out=csv.DictWriter(f,fieldnames=rows[0]);out.writeheader();out.writerows(rows)
def values(key):
    a=np.array([r[key] for r in rows]);y=np.array([r['truth'] for r in rows])
    return np.stack([a==y,(a!=y)&(a!=0),a==0],axis=1).reshape(60,12,3).sum(1)
ix=np.random.default_rng(42).integers(0,60,(10000,60))
for k in ['page','soft','strict','globalflag','full']:
    d=values('full')-values(k)
    print(k,values(k).sum(0),'full minus method',d.sum(0),np.percentile(d[ix].sum(1),[2.5,97.5],axis=0).tolist())
print('flags',sum(r['flag'] for r in rows))
