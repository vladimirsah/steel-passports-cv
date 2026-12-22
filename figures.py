from PIL import Image,ImageDraw,ImageFont
from analysis import assess,load
from pathlib import Path
import numpy as np
font='/System/Library/Fonts/Supplemental/Arial.ttf'
def label(d,xy,s,size=24,color='#162740',anchor='mm'):
    d.text(xy,s,fill=color,font=ImageFont.truetype(font,size),anchor=anchor)
def examples():
    panel=Image.new('RGB',(1400,680),'white')
    d=ImageDraw.Draw(panel)
    for i,(name,caption) in enumerate(zip(['clean','blur','mask','stamp'],['Исходный лист','Размытие и шум','Закрытые значения','Имитация оттиска'])):
        x=700*(i%2);y=340*(i//2)
        label(d,(x+350,y+31),caption,35)
        im=Image.open('data/20_'+name+'.png')
        panel.paste(im.crop((0,105,700,371)),(x,y+65))
    panel.save('figures/inputs.png')
def result(key):
    m,marks=assess(key); y=load('data/'+key+'.json')
    p=Image.new('RGB',(1190,520),'white')
    p.paste(Image.open('data/'+key+'.png').crop((0,104,700,556)),(0,55))
    d=ImageDraw.Draw(p)
    label(d,(350,27),'Расположение полей',29)
    label(d,(943,27),'Принятые значения, МПа',29)
    for x,s in [(830,'Rp0,2'),(1050,'Rm')]:label(d,(x,95),s,28)
    for j,a in enumerate(m['full']):
        x=320+250*(j%2); cy=157+62*(j//2)
        border=('#9b2938' if a and a!=y[j] else '#176854' if a else '#965100')
        d.rectangle((x-80,cy-27,x+80,cy+27),outline=border,width=4)
        label(d,(830+220*(j%2),cy),str(a) if a else 'отказ',32,border)
    p.save('figures/result.png')
if __name__=='__main__':
    examples();result('20_stamp')

def shift():
    from score import evaluate
    y,m=evaluate('30_mask')
    page=Image.new('RGB',(1260,485),'white')
    d=ImageDraw.Draw(page)
    page.paste(Image.open('data/30_mask.png').crop((0,106,700,554)),(0,20))
    for x,s in [(830,'Модель'),(1110,'Проверка')]:
        label(d,(x,59),s,32)
    for i in range(6):
        cy=120+i*62
        for j in range(2):
            k=i*2+j
            for x,method in [(763,'base'),(1043,'quorum')]:
                val=m[method][k]
                color='#8f2835' if val and val!=y[k] else '#1d645a' if val else '#494949'
                label(d,(x+j*131,cy),str(val) if val else '—',33,color)
        d.line((698,cy+31,1248,cy+31),fill='#bac1c8',width=2)
    d.line((963,23,963,462),fill='#939393',width=2)
    page.save('figures/shift.png')
if __name__=='__main__':shift()
