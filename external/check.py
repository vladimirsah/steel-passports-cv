from pathlib import Path
import csv
rows=list(csv.DictReader((Path(__file__).parent/'observations.csv').open()))
for dpi in ['72','120','300']:
    sub=[r for r in rows if r['dpi']==dpi]
    print(dpi,len(sub),len(set((r['doc'],r['page']) for r in sub)),sum(r['truth']=='0' for r in sub))
    for k in ['pageOCR','crop','agreement']:
        print(k, 'correct, incorrect, skipped, empty correct, empty incorrect')
        for d in ['all',*sorted(set(r['doc'] for r in sub))]:
            s=[r for r in sub if r['doc']==d or d=='all']
            print(d,[sum(a==b and a!='0' for a,b in [(r[k],r['truth']) for r in s]),
                sum(r[k]!=r['truth'] and '0' not in (r[k],r['truth']) for r in s),
                sum(r[k]=='0' and r['truth']!='0' for r in s),
                sum(r[k]==r['truth']=='0' for r in s),
                sum(r[k]!='0' and r['truth']=='0' for r in s)])
