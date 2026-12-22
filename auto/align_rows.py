"""Align two sorted lists of centres without using the detector's row IDs."""
from functools import lru_cache

def align(obs):
    a,b=[sorted((tuple(v) for v in obs if v[3]==r),key=lambda v:v[1]) for r in 'YT']
    @lru_cache(None)
    def cost(i,j):
        if i==len(a) and j==len(b): return 0,()
        options=[]
        def take(d,step,points):
            v,rows=cost(*step)
            options.append((v+d,(points,)+rows))
        if i<len(a) and j<len(b):
            take(abs(a[i][1]-b[j][1]),(i+1,j+1),(a[i],b[j]))
        if i<len(a):take(8,(i+1,j),(a[i],))
        if j<len(b):take(8,(i,j+1),(b[j],))
        return min(options,key=lambda o:o[0])
    rows=sorted(cost(0,0)[1],key=lambda row:sum(x[1] for x in row)/len(row))
    return [list(z[:4])+[i] for i,row in enumerate(rows) for z in row]
