from metrics import iou
def measure(pred,labels,keys,mode):
    n=fields=hits=tight=filled=blank=wrongblank=0
    counts=[0]*6
    for k in keys:
        p=pred[k][mode]['fields']
        index={(v['role'],v['row']):v for v in p}
        assert len(index)==len(p)
        n+=len(p)
        for f in labels[k]:
            fields+=1
            g=index.get((f['role'],f['row']))
            j=iou(f['box'],g['box']) if g else 0
            hits+=j>=.5;tight+=j>=.75
            a,b=(g['page'],g['ocr']) if g else (0,0)
            t=f['value']
            if t==0:blank+=1;wrongblank+=bool(a or b)
            if not t:continue
            filled+=1
            for i,v in enumerate([a,b]):
                counts[i*3]+=v==t;counts[i*3+1]+=bool(v and v!=t);counts[i*3+2]+=v==t and j>=.5
    return [fields,n,hits,tight,filled,blank,wrongblank,*counts]
