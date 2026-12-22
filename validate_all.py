"""Recompute the reported metrics and sanity-check the stored data, without inference."""
import csv, subprocess, sys, re, json
from pathlib import Path
from collections import Counter
def run(path,report=None):
    text=subprocess.check_output([sys.executable,path],text=True)
    if report:
        assert Path(report).read_text().split()==text.split(),report
    return text
run('analysis.py','results.txt')
run('score.py','vlm-results.txt')
run('verify.py')
run('series2/report.py','series2/results.txt')
run('series2/mixed_stats.py','series2/mixed/results.txt')
run('series2/confirm.py','series2/confirmation.txt')
run('external/evaluate.py','external/transfer.txt')
run('external/check.py','external/results.txt')
assert len(list(Path('series2/images').glob('*.png')))==6060
assert len(list(Path('data').glob('*.png')))==400
for n in range(1000):
    assert len(json.loads(Path(f'series2/images/{n:04}.json').read_text()))==12
    for k in range(6):
        assert Path(f'series2/images/{n:04}_{k}.png').stat().st_size>1000
second=list(csv.DictReader(open('series2/paired.csv')))
mixed=list(csv.DictReader(open('series2/mixed/paired.csv')))
assert {r['n'] for r in second}.isdisjoint({r['n'] for r in mixed})
for key,t,rows in [('soft',(6054,312,834),second),('full',(5771,264,1165),second),('qwen',(692,16,12),second),('qcheck',(620,5,95),second),('full',(491,58,171),mixed),('globalflag',(460,20,240),mixed)]:
    r=[a for a in rows if a[key]]
    assert (sum(a[key]==a['truth'] for a in r),sum(a[key] not in ('0',a['truth']) for a in r),sum(a[key]=='0' for a in r))==t
src=Path('article.tex').read_text()
cites=list(dict.fromkeys(k for s in re.findall(r'\\cite\{([^}]+)\}',src) for k in s.split(',')))
bib=re.findall(r'\\bibitem\{([^}]+)\}',src)
assert cites==bib,(cites,bib)
assert set(re.findall(r'\\ref\{([^}]+)\}',src))==set(re.findall(r'\\label\{([^}]+)\}',src))
print('Verified',len(bib),'references, 6460 images, all stored metric reports and cohort separation.')
print(run('auto/check.py').strip())
run('auto/summary.py','auto/level2/report.txt')
run('auto/stress.py','auto/level2/stress.txt')
assert len(list(Path('auto/level2/stress').glob('*.png')))==48
print('Verified 34 additional scans, 48 synthetic tables, 6508 images in total.')
run('auto/transfer_stats.py','auto/transfer/report.txt')
run('auto/paired_read.py','auto/transfer/reads.txt')
print('Verified 22 new PDFs by manifest, 102 labeled fields and 34 compound readings.')
run('auto/precision_stats.py','auto/decimal/report.txt')
run('auto/decimal_stress.py','auto/decimal/stress.txt')
assert len(list(Path('auto/decimal/synthetic').glob('[0-9]*.png')))==72
print('Verified 23 further pages, 94 reference regions and 72 synthetic pages. Total 6580 synthetic pages.')
run('auto/fraction_stats.py','auto/fraction/report.txt')
print('Verified v7 regression on 143 pages and replayed OCR for 19 additional pages plus one duplicate.')
run('auto/address_stats.py','auto/blind/report.txt')
print('Verified two frozen address experiments, 41 test pages and upstream perturbation metrics.')
run('auto/third_stats.py','auto/third/report.txt')
print('Verified third experiment, 26 new pages, regression on 184 pages and exploratory prefix filter.')
run('auto/fourth_stats.py','auto/fourth/report.txt')
print('Verified fourth experiment, 22 pages, heat and specimen IDs, reannotation and sensitivity.')
print(subprocess.check_output([sys.executable,'dataset/export.py','--check'],text=True).strip())
run('auto/fifth_stats.py','auto/fifth/report.txt')
run('auto/fifth_sensitivity.py','auto/fifth/sensitivity.txt')
print('Verified fifth series, both versions, leave-one-manufacturer-out and box sensitivity.')
run('auto/sixth_stats.py','auto/sixth/report.txt')
print('Verified sixth series, 23 pages, sealed outputs, repeat annotation and exclusions.')
run('auto/seventh_stats.py','auto/seventh/report.txt')
run('auto/hidden_risk.py','auto/seventh/risk.txt')
print('Verified seventh series, alignment, reference-column deletions and sample selection.')
run('auto/review_sample.py','auto/seventh/review.txt')
print('Verified repeat annotation on 11 pages and the effect on simulated deletions.')
