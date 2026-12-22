"""Generate and evaluate independent controlled images with decimal and slash notation."""
import sys,subprocess,itertools,json
from pathlib import Path
from decimal import Decimal
from PIL import Image,ImageFont,ImageDraw
from sparse import tight
from precision import locate,prior,tokens,read_value
from fusion import page_value
from metrics import iou
root=Path(__file__).parent/'decimal/synthetic'
def create(n,width,font,skew,fmt,flip):
    im=Image.new('L',(2350,1662),255)
    d=ImageDraw.Draw(im);labels=[]
    def text(x,y,s,size=22):
        face=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+font+'.ttf',size)
        d.text((x,y),s,anchor='mm',font=face,fill=0)
    x=1150-width;y=640
    text(1150,y-24,'Механические свойства',25)
    for i in range(3):d.line((x+i*width,y,x+i*width,y+272),fill=0,width=2)
    for z in [0,96,140,184,228,272]:d.line((x,y+z,x+2*width,y+z),fill=0,width=2)
    for i,role in enumerate('YT' if not flip else 'TY'):
        left=x+i*width;c=left+width//2
        for j,s in enumerate(['Предел','текучести','Н/мм²'] if role=='Y' else ['Временное','сопротивление','Н/мм²']):
            text(c,y+16+j*29,s,18)
        for row in range(4):
            t=y+96+row*44
            v=320+row*13+(role=='T')*151
            val=str(v)+('/'+str(v+5) if fmt=='/' else fmt+['5','25','7','08'][row])
            text(c,t+22,val,24)
            dx=round((t+22-800)*skew)
            labels.append(dict(row=row,role=role,box=[left+dx,t,left+width+dx,t+44],value=val))
    if skew:im=im.transform(im.size,Image.Transform.AFFINE,(1,-skew,800*skew,0,1,0),Image.Resampling.BICUBIC,fillcolor=255)
    im.save(root/f'{n}.png')
    return dict(width=width,font=font,skew=skew,fmt=fmt,flip=flip,labels=labels)
if len(sys.argv)>1:
    root.mkdir(exist_ok=True)
    data=[create(n,*args) for n,args in enumerate(itertools.product([140,190,240],['Arial','Times New Roman'],[0,.035],['.',',','/'],[False,True]))]
    (root/'labels.json').write_text(json.dumps(data,indent=2))
    subprocess.run([sys.argv[1]]+[str(root/f'{n}.png') for n in range(len(data))],check=True)
data=json.load(open(root/'labels.json'))
for mode,fn in [('v5',prior),('v6',locate),('v5_tight',prior),('v6_tight',locate)]:
    for fmt in ['.',',','/']:
        c=[0]*7
        for n,g in enumerate(data):
            if g['fmt']!=fmt:continue
            im=Image.open(root/f'{n}.png');hits=json.load(open(root/f'{n}.png.json'))
            fields,_=fn(im,hits)
            if mode.endswith('_tight') and not fields:
                hits=tight(im,root/f'tight{n}.png',sys.argv[1] if len(sys.argv)>1 else None)
                fields,_=fn(im,hits)
            c[1]+=len(fields)
            for f in g['labels']:
                c[0]+=1
                p=next((v for v in fields if v['role']==f['role'] and v['row']==f['row']),None)
                if p is None:continue
                a=p['box'];b=f['box'];j=iou(a,b)
                x=max(0,min(a[2],b[2])-max(a[0],b[0]))/(max(a[2],b[2])-min(a[0],b[0]))
                c[2]+=j>=.5;c[3]+=j>=.75;c[4]+=x>=.75
                if fmt=='/':continue
                v=read_value(a,list(tokens(hits,*im.size))) if mode.startswith('v6') else page_value(a,hits,*im.size)
                if v:
                    if Decimal(v)==Decimal(f['value'].replace(',','.')):c[5]+=1
                    else:c[6]+=1
        print(mode,fmt,'refs output J50 J75 X75 exact wrong',*c)
