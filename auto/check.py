from pathlib import Path
import hashlib,subprocess,sys,json
root=Path(__file__).parent
assert hashlib.sha256((root/'detect.py').read_bytes()).hexdigest()==(root/'test/detector.sha256').read_text().split()[0]
seen=set()
for group,n,total in [('.',48,154),('test',16,52)]:
    folder=root/group
    def load(name):return json.loads((folder/(name+'.json')).read_text())
    labels=load('labels');manual=load('manual');pred=load('predictions');hashes=load('hashes')
    assert set(labels)==set(manual)==set(pred)==set(hashes)==set(load('sources'))==set(load('page'))
    assert len(labels)==len(set(hashes.values()))==n and not seen.intersection(hashes.values())
    seen.update(hashes.values())
    assert sum(map(len,labels.values()))==total
    for k in labels:
        assert labels[k]==[{a:b for a,b in item.items() if a!='ocr'} for item in manual[k]]
        assert labels[k] or not pred[k]['fields']
        for fields in [labels[k],pred[k]['fields']]:
            assert len({(f['role'],f['row']) for f in fields})==len(fields)
    for script,report in [('metrics','report'),('fusion','fusion')]:
        text=subprocess.check_output([sys.executable,str(root/(script+'.py')),group],text=True)
        assert text.split()==(folder/(report+'.txt')).read_text().split()
print('Verified 64 unique PDF hashes, 206 reference fields and localization/reading scores.')
