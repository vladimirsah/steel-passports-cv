from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,os,json,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
def layout(n):
    return [((320,570),206,62),((220,485),176,67),((285,520),228,57)][n%3]
def make(n):
    r=random.Random(236000+n)
    xs,y0,step=layout(n)
    font=Path(os.environ.get("FONT_DIR","/System/Library/Fonts/Supplemental"))/['Arial.ttf','Times New Roman.ttf','Verdana.ttf'][(n//3)%3]
    im=Image.new('L',(700,620),255); d=ImageDraw.Draw(im)
    def write(x,y,t,k):
        d.text((x,y),t,fill=16,font=ImageFont.truetype(str(font),k),anchor='mm')
    write(350,37,['Паспорт стали','Испытания проката','Паспорт листовой стали'][n%3]+f'  № {2000+n}',30)
    write(350,595,'Синтетический образец',17)
    top=y0-step-step//2
    for i in range(8):
        if n%3!=2 or i in [0,1,7]: d.line((14,top+i*step,681,top+i*step),65,2)
    for x in [14,xs[0]-107,(xs[0]+xs[1])//2,681]:
        if n%3!=1:d.line((x,top,x,top+7*step),65,2)
    num=(xs[0]-93)//2
    for x,s in zip([num,*xs],['№','Rp0,2 (МПа)','Rm (МПа)']):write(x,y0-step,s,23)
    vals=[]; points=[]
    for i in range(6):
        a=r.randint(225,548); vals.extend([a,a+r.randint(40,219)])
        y=y0+step*i
        write(num,y,str(i+1),24)
        for x,t in zip(xs,vals[-2:]):
            px=x+r.randint(-5,5); py=y+r.randint(-3,3)
            write(px,py,str(t),r.randint(28,34));points.append((px,py))
    for k in range(6):
        img=im.copy(); pen=ImageDraw.Draw(img)
        for j in r.sample(range(12),6):
            x,y=points[j];x+=r.randint(-21,21)
            if k==1:pen.line((x-8,y-10,x+6,y+11),fill=r.randint(10,95),width=r.randint(3,6))
            if k==2:
                for a in range(-23,24):
                    p=1-(a/24)**2
                    for b in range(-16,17):
                        c=x+a+b//3;v=img.getpixel((c,y+b));img.putpixel((c,y+b),round(v+(255-v)*p))
            if k==3:
                for a in range(-5,6):
                    pen.line((x-10+a,y-25,x+10+a,y+25),fill=98 if a<0 else 248,width=1)
            if k==5:
                x+=r.randint(-45,45);y+=r.randint(-12,12)
                pen.ellipse((x-39,y-20,x+39,y+20),outline=60,width=3)
                pen.line((x-36,y+7,x+36,y-6),fill=65,width=2)
        if k==4: img=img.rotate(r.choice([-1,1])*r.uniform(1,3),resample=Image.Resampling.BICUBIC,fillcolor=255)
        stem=f'{n:04}_{k}'
        img.save(root/'images'/(stem+'.png'),compress_level=2)
    (root/'images'/f'{n:04}.json').write_text(json.dumps(vals))
if __name__=='__main__':
    for n in range(int(sys.argv[1]) if len(sys.argv)>1 else 1000):make(n)
