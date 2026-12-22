"""Evaluate by (page, role, row). None is unreadable, 0 an empty cell."""
import json,sys,hashlib
from pathlib import Path
from metrics import iou
base=Path(__file__).parent
root=base/'transfer'
for line in (root/'frozen.sha256').read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256((base/Path(name).name).read_bytes()).hexdigest()==digest
pred=json.load(open(root/'results.json'));labels={};hashes=set()
groups={}
for group in ['.','test','level2','transfer']:
    gold=json.load(open(base/group/'labels.json'))
    sha=json.load(open(base/group/'hashes.json'))
    assert set(gold)==set(sha)==set(json.load(open(base/group/'sources.json')))
    assert not hashes.intersection(sha.values()) and len(set(sha.values()))==len(sha)
    hashes.update(sha.values())
    labels.update(gold)
    groups[group]=list(gold)
assert set(pred)==set(labels)
groups['revision']=[k for k in groups['level2'] if k[0] in '125']
groups['other']=[k for k in labels if k not in groups['revision']+groups['transfer']]
groups['compound']=[k for k in groups['transfer'] if any(v['value'] is None for v in labels[k])]
groups['single']=[k for k in groups['transfer'] if k not in groups['compound']]
from measures import measure
def stats(keys,mode):return measure(pred,labels,keys,mode)
print('group mode refs pred J50 J75 known blank erroneous_blank page_ok page_err page_joint crop_ok crop_err crop_joint')
for key,keys in groups.items():
    for m in ['v4','v5']:print(key,m,*stats(keys,m))

for k in groups['revision']+groups['transfer']:
    print(k,pred[k]['v5']['method'],stats([k],'v4')[2],'=>',*stats([k],'v5'))
diff=[stats([k],'v5')[2]-stats([k],'v4')[2] for k in groups['transfer']]
print('documents improved, unchanged, worse:',sum(d>0 for d in diff),diff.count(0),sum(d<0 for d in diff))
for k,items in json.load(open(root/'original_boxes.json')).items():
    for item in items:
        for i in [1,3]:item['box'][i]-={'5005':280,'5009':320}[k]
    assert items==labels[k]
