from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
from hierarchy import refine
base=Path(__file__).parent
root=base/'level2'
out=Image.new('RGB',(1100,1390),'white')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',37)
y=0
def draw(im,fields,box,label):
    global y
    panel=im.convert('RGB')
    d=ImageDraw.Draw(panel)
    for f in fields:d.rectangle(f['box'],outline=('#00776f' if f['role']=='Y' else '#a8341e'),width=3)
    panel=panel.crop(box)
    panel=panel.resize((1080,round(panel.height*1080/panel.width)))
    ImageDraw.Draw(out).text((10,y+4),label,fill='black',font=font)
    out.paste(panel,(10,y+56));y+=panel.height+74
p=root/'stress/31.png'
im=Image.open(p)
fields,_=refine(im,json.load(open(str(p)+'.json')))
draw(im,fields,(615,550,1375,851),'а) Два состояния, прокатка справа')
k='3109'
draw(Image.open(Path(sys.argv[1])/(k+'.png')),json.load(open(root/'results.json'))[k]['new']['fields'],(165,875,564,1068),'б) Отношение между двумя показателями')
out.crop((0,0,out.width,y)).save(base.parent/'figures/condition.png')
