"""Small evaluation regions from the held-out scans. Outlines use the actual measured coordinates."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent
gold=json.load(open(root/'test/labels.json'))
pred=json.load(open(root/'test/predictions.json'))
def panel(k,region,fields,clr):
    x,y,r,b=region
    im=Image.open(Path(sys.argv[1])/(k+'.png')).crop(region).convert('RGB')
    d=ImageDraw.Draw(im)
    for f in fields:
        l,t,r,b=f['box']
        d.rectangle((l-x,t-y,r-x,b-y),outline=clr,width=3)
    return im.resize((1080,round(im.height*1080/im.width)))
def stack(name,items):
    im=Image.new('RGB',(1080,sum(a.height+62 for a,_ in items)),'white')
    d=ImageDraw.Draw(im);y=0
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',38)
    for a,title in items:
        d.text((0,y+6),title,font=font,fill='#152936');im.paste(a,(0,y+56));y+=62+a.height
    im.save(root.parent/'figures'/name)
teal='#007874';red='#bb421d'
stack('localized.png',[(panel('1119',(618,970,1120,1308),pred['1119']['fields'],teal),'а) Обозначения и единицы измерения'),
(panel('2101',(430,883,866,1107),pred['2101']['fields'],teal),'б) Словесные заголовки, строки без линеек')])
reg=(675,960,1450,1338)
stack('nested.png',[(panel('1107',reg,gold['1107'],teal),'а) Эталон для состояния прокатки'),(panel('1107',reg,pred['1107']['fields'],red),'б) Автоматически выделенные области')])
