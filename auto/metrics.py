from pathlib import Path
import json,csv,statistics
import sys
root=Path(__file__).parent / (sys.argv[1] if len(sys.argv)>1 else '.')
def iou(a,b):
    def area(t):return max(0,t[2]-t[0])*max(0,t[3]-t[1])
    inter=area((max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])))
    return inter/(area(a)+area(b)-inter)
def rows():
    p=json.load(open(root/'predictions.json'));g=json.load(open(root/'manual.json'))
    results=[]
    for k,fields in g.items():
        pred=p[k]['fields']
        for f in fields:
            z=next((x for x in pred if f['row']==x['row'] and f['role']==x['role']),None)
            overlap=iou(f['box'],z['box']) if z else 0
            results.append(dict(id=k,row=f['row'],role=f['role'],truth=f['value'],manual=f['ocr'],auto=z['ocr'] if z else 0,iou=overlap))
    return p,g,results
def report():
    p,g,r=rows()
    with open(root/'scores.csv','w') as f:
        out=csv.DictWriter(f,fieldnames=r[0]);out.writeheader();out.writerows(r)
    for k in g:
        if not g[k] and not p[k]['fields']:continue
        sub=[v for v in r if v['id']==k]
        print(k,p[k]['method'],len(sub),len(p[k]['fields']),sum(v['iou']>=.5 for v in sub),[(v['truth'],v['manual'],v['auto']) for v in sub if v['manual']!=v['truth'] or v['auto']!=v['truth']])
    for group in ['all'] if root.name=='test' else ['all','grid','part','none','empty']:
        keys=[k for k in g if group=='all' or group==('empty' if not g[k] else 'grid' if k[:2] in ['11','18'] or k=='1603' else 'part' if k in ['2001','2002','2009'] else 'none')]
        sub=[v for v in r if v['id'] in keys];pred=sum(len(p[k]['fields']) for k in keys)
        print(group,len(keys),'found docs',sum(bool(p[k]['fields']) for k in keys),'fields',len(sub),'pred',pred,'IoU .5/.75',*[sum(v['iou']>=t for v in sub) for t in [.5,.75]],'median',round(statistics.median(v['iou'] for v in sub),3) if sub else '-')
        for s in ['manual','auto']:
            print(s,'correct,wrong,missed,blank,filled',*[sum(c(v['truth'],v[s]) for v in sub) for c in [lambda a,b:a==b!=0,lambda a,b:a!=b and a*b>0,lambda a,b:a!=0 and b==0,lambda a,b:a==b==0,lambda a,b:a==0 and b!=0]])
    print('both',sum(v['iou']>=.5 and v['truth']==v['auto']!=0 for v in r),'only manual',sum(v['truth']==v['manual']!=0 and v['auto']!=v['truth'] for v in r),'only auto',sum(v['truth']==v['auto']!=0 and v['manual']!=v['truth'] for v in r))
if __name__=='__main__':report()
