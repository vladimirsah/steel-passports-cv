"""Evaluate by (page, role, row). None is unreadable, 0 an empty cell."""
import json,sys,hashlib
from pathlib import Path
from metrics import iou
base=Path(__file__).parent
root=base/'level2'
for line in (root/'frozen.sha256').read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256((base/Path(name).name).read_bytes()).hexdigest()==digest
pred=json.load(open(root/'results.json'));labels={};hashes=set()
groups={}
for group in ['.','test','level2']:
    gold=json.load(open(base/group/'labels.json'))
    sha=json.load(open(base/group/'hashes.json'))
    assert set(gold)==set(sha)==set(json.load(open(base/group/'sources.json')))
    assert not hashes.intersection(sha.values()) and len(set(sha.values()))==len(sha)
    hashes.update(sha.values())
    labels.update(gold)
    groups[group]=list(gold)
assert set(pred)==set(labels)
for digit in '34125':groups['new'+digit]=[k for k in groups['level2'] if k.startswith(digit)]
from measures import measure
def stats(keys,mode):return measure(pred,labels,keys,mode)
print('group mode refs pred J50 J75 known blank erroneous_blank page_ok page_err page_joint crop_ok crop_err crop_joint')
for key,keys in groups.items():
    for m in ['old','new']:print(key,m,*stats(keys,m))
for k in labels:
    if pred[k]['old']!=pred[k]['new'] or k in groups['level2']:
        print(k,pred[k]['new']['method'],*stats([k],'new'))
