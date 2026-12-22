"""Generate paired pages and capture local Ollama predictions. Python 3.12."""
import os, io, json, base64, random, time, urllib.request, sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FONT=os.getenv("PASSPORT_FONT","/System/Library/Fonts/Supplemental/Arial.ttf")
X=(320,570)
Y=206
H=62
def generate(n):
    font=FONT if n%20<10 else os.getenv("PASSPORT_SERIF","/System/Library/Fonts/Supplemental/Times New Roman.ttf")
    rng=random.Random(1860+n)
    page=Image.new("L",(700,620),255)
    d=ImageDraw.Draw(page)
    def write(x,y,s,size=30):
        d.text((x,y),s,font=ImageFont.truetype(font,size),anchor="mm",fill=18)
    write(350,39,f"ПАСПОРТ СТАЛИ   № {1000+n}",34)
    write(350,91,"Результаты испытаний на растяжение",25)
    for x in (20,195,445,680): d.line((x,113,x,547),45,2)
    for i in range(8): d.line((20,113+i*H,680,113+i*H),45,2)
    for x,s in zip((108,*X),("Образец","Rp0,2  (МПа)","Rm  (МПа)")): write(x,144,s,25)
    write(350,580,"Учебный образец   •   Синтетические данные",20)
    vals=[]
    for i in range(6):
        a=rng.randint(230,540)
        vals.extend([a,a+rng.randint(45,210)])
        write(108,Y+i*H,str(i+1),26)
        for x,v in zip(X,vals[-2:]): write(x,Y+i*H,str(v),34)
    masked=rng.sample(range(12),3)
    for mode in ('clean','blur','mask','stamp'):
        im=page.copy()
        if mode=='blur':
            a=np.asarray(im.filter(ImageFilter.GaussianBlur(2.6)),dtype=float)
            im=Image.fromarray(np.clip(a+np.random.default_rng(n).normal(0,10,a.shape),0,255).astype('uint8'))
        if mode=='stamp':
            pen=ImageDraw.Draw(im)
            for i in range(6):
                x,y=X[rng.randrange(2)],Y+i*H
                u,v=rng.randint(-9,9),rng.randint(-9,9)
                pen.line((x-69,y+u,x+69,y+v),fill=55,width=4)
                pen.ellipse((x-42,y-23,x+42,y+23),outline=55,width=3)
        if mode=='mask':
            for j in masked:
                x,y=X[j%2],Y+j//2*H
                ImageDraw.Draw(im).rectangle((x-62,y-22,x+62,y+22),fill=105)
        stem=f'{n:02}_{mode}'
        im.save('data/'+stem+'.png')
        Path('data/'+stem+'.json').write_text(json.dumps([None if mode=='mask' and j in masked else v for j,v in enumerate(vals)]))
def run(path):
    dest=Path('raw',path.stem+'.json')
    if dest.exists():return
    ask="Transcribe six rows in order. Return only a array of six pairs [[Rp1,Rm1],[Rp2,Rm2],...,[Rp6,Rm6]], excluding sample numbers. Use 0 for each covered or unreadable cell. Never guess."
    req=dict(model='qwen3-vl:2b',prompt='<|im_start|>user\n[img-0]'+ask+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n',raw=True,images=[base64.b64encode(path.read_bytes()).decode()],stream=False,
             format=dict(type='array',items=dict(type='array',items=dict(type='integer'),minItems=2,maxItems=2),minItems=6,maxItems=6),
             options=dict(temperature=0,seed=42,num_ctx=4096,num_predict=180))
    start=time.monotonic()
    with urllib.request.urlopen('http://127.0.0.1:11434/api/generate',json.dumps(req).encode(),timeout=300) as f: r=json.load(f)
    r.pop('thinking',None);r.pop('context',None)
    r['prompt']=ask
    r['wall']=time.monotonic()-start
    print(path,round(r['wall'],2),r['response'],flush=True)
    dest.write_text(json.dumps(r,indent=2))
if __name__=='__main__':
    for n in range(int(sys.argv[1])):
        n=20+n//2+10*(n%2) if '--generate-only' not in sys.argv and int(sys.argv[1])<=20 else n
        generate(n)
        if '--generate-only' not in sys.argv:
            for m in ['clean','blur','mask','stamp']: run(Path(f'data/{n:02}_{m}.png'))
