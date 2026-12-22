"""Diagnostic perturbation before table detection, no access to labels."""
import sys,json,re
from pathlib import Path
from PIL import Image
import address,address2
b=Path(__file__).parent/'blind'
out={}
for group,path,detector in [('old',sys.argv[1],address),('second',sys.argv[2],address2)]:
 out[group]={}
 for k,(_,obs,_) in json.load(open(b/(group+'.json'))).items():
    if not obs:continue
    p=Path(path)/(k+'.png');im=Image.open(p).convert('L');w,h=im.size
    hits=json.load(open(str(p)+'.json'))
    assert detector.observations(im,hits)[1]==obs
    cases=[]
    for i,t in enumerate(obs):
        ids=[j for j,v in enumerate(hits) if round(v['x']*w)==t[0] and round(v['y']*h)==t[1] and re.fullmatch(r'\d+(?:[.,]\d+)?',v['text'].strip())]
        if len(ids)!=1:continue
        j=ids[0]
        _,a=detector.observations(im,hits[:j]+hits[j+1:])
        cases.append([i,a])
    out[group][k]=cases
(b/'upstream.json').write_text(json.dumps(out))
