"""Controlled test of two-tier headings. Full-page Vision first, then both frozen methods."""
import itertools,sys,subprocess,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from hierarchy import refine,baseline
from fusion import page_value
from metrics import iou
root=Path(__file__).parent/'level2'/'stress'
def create(n,font,delta,swap,reverse,both):
    im=Image.new('L',(2350,1662),255);draw=ImageDraw.Draw(im)
    face=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+font+'.ttf',23)
    def line(x,y,r,b):draw.line((x,y,r,b),fill=0,width=2)
    def text(x,y,s):draw.text((x,y),s,font=face,anchor='mm',fill=0)
    x=715+delta;y=640+delta
    text(x+360,y-29,'Результаты механических испытаний проката')
    gold=[]
    for a in [0,56,120,160,200,240,280]:line(x,y+a,x+720,y+a)
    for a in [0,360,720]:line(x+a,y,x+a,y+280)
    for i,role in enumerate('TY' if reverse else 'YT'):
        l=x+i*360
        text(l+180,y+15,'Временное' if role=='T' else 'Предел текучести')
        text(l+180,y+41,'сопротивление, Н/мм²' if role=='T' else 'Н/мм²')
        line(l+180,y+56,l+180,y+280)
        for j in [0,1]:
            chosen=j==swap
            left=l+j*180;c=left+90
            text(c,y+73,'в состоянии' if chosen else 'после печного')
            text(c,y+101,'прокатки' if chosen else 'нагрева')
            for row in range(4):
                t=y+120+40*row
                v=550+row*7+delta//4+100*(role=='T')+23*(not chosen)
                text(c,t+20,str(v) if chosen or both else '-')
                if chosen:gold.append(dict(role=role,row=row,box=[left,t,left+180,t+40],value=v))
    im.save(root/f'{n}.png')
    return dict(font=font,shift=delta,target=swap,reverse=reverse,both=both,labels=gold)
def main():
    if len(sys.argv)>1:
        root.mkdir(exist_ok=True)
        meta=[create(n,*args) for n,args in enumerate(itertools.product(['Arial','Times New Roman'],[-80,0,80],[0,1],[0,1],[0,1]))]
        (root/'labels.json').write_text(json.dumps(meta))
        subprocess.run([sys.argv[1]]+[str(root/f'{n}.png') for n in range(len(meta))],check=True)
    meta=json.loads((root/'labels.json').read_text())
    for name,fn in [('old',baseline),('new',refine)]:
        results=[]
        for n,item in enumerate(meta):
            im=Image.open(root/f'{n}.png');hits=json.load(open(root/f'{n}.png.json'))
            boxes,mode=fn(im,hits)
            scores=[0,0,0,0]
            for f in item['labels']:
                p=next((v for v in boxes if v['role']==f['role'] and v['row']==f['row']),None)
                if not p:continue
                j=iou(f['box'],p['box'])
                a=page_value(p['box'],hits,*im.size)
                for i,v in enumerate([j>=.5,j>=.75,a==f['value'] and j>=.5,a!=0 and a!=f['value']]):scores[i]+=v
            results.append((item,len(boxes),scores,mode))
        for key in ['all','target','both','reverse','font']:
            for value in (['all'] if key=='all' else sorted(set(x[key] for x in meta))):
                sub=[v for v in results if key=='all' or v[0][key]==value]
                print(name,key,value,'refs predicted J50 J75 joint wrong splits',len(sub)*8,sum(v[1] for v in sub),*[sum(v[2][i] for v in sub) for i in range(4)],sum('split' in v[3] for v in sub))
if __name__=='__main__':main()
