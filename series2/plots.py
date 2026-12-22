from generate import root,layout
from PIL import Image,ImageDraw,ImageFont
import csv,os
from pathlib import Path
out=root.parent/'figures'
def txt(x,y,t,k=31,fill='#172e42',align='mm'):
    d.text((x,y),t,fill=fill,font=ImageFont.truetype(str(Path(os.environ.get("FONT_DIR","/System/Library/Fonts/Supplemental"))/'Arial.ttf'),k),anchor=align)
pic=Image.new('RGB',(1400,870),'white')
d=ImageDraw.Draw(pic)
names=['Без помех','Штрих','Блик','Складка','Поворот','Оттиск']
for k in range(6):
    n=k%3
    x=700*(k%2);y=290*(k//2)
    src=Image.open(root/'images'/f'{n:04}_{k}.png')
    h=layout(n)[1]-104
    pic.paste(src.crop((0,h,700,h+210)),(x,y+65))
    txt(x+350,y+31,names[k],38)
pic.save(out/'six.png')
def graph(labels,title,left,right,legend,file):
    global d
    w=1100;h=166+len(labels)*105
    pic=Image.new('RGB',(w,h),'white');d=ImageDraw.Draw(pic)
    txt(18,28,title,34,align='lm')
    scale=725/max(left+right)
    for i,(name,col) in enumerate(zip(legend,['#214f72','#a64419'])):
        x=24+i*505
        d.rectangle((x,73,x+44,100),fill=col);txt(x+58,87,name,30,align='lm')
    for i,t in enumerate(labels):
        y=177+i*105
        txt(20,y,t,31,align='lm')
        for k,(v,col) in enumerate(zip([left[i],right[i]],['#214f72','#a64419'])):
            z=y-20+k*40
            x=232+int(v*scale)
            if v:d.rectangle((232,z-14,x,z+14),fill=col)
            txt(x+12,z,str(v),30,col,'lm')
    pic.save(out/file)
a=list(csv.DictReader(open(root.parent/'external'/'observations.csv')))
def correct(k):
    return [sum(r[k]==r['truth']!='0' for r in a if r['dpi']==dpi) for dpi in ['72','120','300']]
graph(['72','120','300'],'Верно прочитано из 64 чисел', correct('crop'),correct('shifted'),['Точные границы','Смещение вниз'],'resolution.png')
if (root/'paired.csv').exists():
    table=list(csv.DictReader(open(root/'paired.csv')))
    def err(m):return [sum(r[m]!='0' and r[m]!=r['truth'] for r in table if int(r['k'])==k) for k in range(6)]
    graph(names,'Ошибки на 1200 полях каждого режима',err('soft'),err('full'),['Мягкое правило','Выбор по полосам'],'modes.png')
