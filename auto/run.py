from detect import locate
import sys,json,subprocess
from pathlib import Path
from PIL import Image
if __name__=='__main__':root=Path(__file__).resolve().parent / (sys.argv[2] if len(sys.argv)>2 else '.')
if __name__=='__main__':cache=Path(sys.argv[1]).resolve()
def read_fields(k,im,fields,mode):
    paths=[]
    for j,f in enumerate(fields):
        l,t,r,b=f['box']
        p=cache/f'{mode}_{k}_{j}.png'
        im.crop((l+3,t+2,r-3,b-2)).save(p);paths.append(p)
    if paths:subprocess.run([str(cache/'read'),*map(str,paths)],check=True)
    for p,f in zip(paths,fields):
        h=json.load(open(str(p)+'.json'))
        text=h[0]['text'] if len(h)==1 else ''
        f['ocr']=int(text) if text.isascii() and len(text)==3 and text.isdigit() else 0
if __name__=='__main__':
    result={}
    for k in json.load(open(root/'sources.json')):
        img=Image.open(cache/(k+'.png')).convert('L')
        fields,method=locate(img,json.load(open(cache/(k+'.png.json'))))
        read_fields(k,img,fields,'pred')
        result[k]=dict(fields=fields,method=method)
    json.dump(result,open(root/'predictions.json','w'),indent=2)
    ref=json.load(open(root/'labels.json'))
    for k,fields in ref.items():
        if fields:read_fields(k,Image.open(cache/(k+'.png')).convert('L'),fields,'ref')
    json.dump(ref,open(root/'manual.json','w'),indent=2)
