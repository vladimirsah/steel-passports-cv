import csv
from report import guard,root
rows=[r for r in csv.DictReader(open(root/'paired.csv')) if r['qwen']]
for rule in ['either','both','no_conflict']:
    preds=[]
    for i in range(0,len(rows),12):
        out=[]
        for r in rows[i:i+12]:
            a,b,q=[int(r[k]) for k in ('page','crop','qwen')]
            accept={'either':q in (a,b),'both':q==a==b,'no_conflict':set([a,b])-{0}=={q}}[rule]
            out.append(q if accept else 0)
        preds+=guard(out)
    print(rule,sum(x==int(r['truth']) for x,r in zip(preds,rows)),sum(x!=0 and x!=int(r['truth']) for x,r in zip(preds,rows)),preds.count(0))
