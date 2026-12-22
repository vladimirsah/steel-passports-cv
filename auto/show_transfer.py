"""Diagnostic overlay with frozen boxes, before and after the second pass."""
import json,sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
base=Path(__file__).parent
pred=json.load(open(base/'transfer/results.json'))
out=Image.new('RGB',(1080,1350),'white')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',37)
y=0
for k,area,title in [('6202',(219,1695,681,2014),'а) Парные результаты, шесть совпадений'),('6201',(178,1802,588,2137),'б) Узкие рамки внутри широких ячеек')]:
    im=Image.open(Path(sys.argv[1])/(k+'.png')).convert('RGB')
    d=ImageDraw.Draw(im)
    for f in pred[k]['v5']['fields']:
        d.rectangle(f['box'],outline='#00756b' if f['role']=='Y' else '#aa3e25',width=2)
    a=im.crop(area);a=a.resize((745,round(745*a.height/a.width)))
    ImageDraw.Draw(out).text((12,y+4),title,font=font,fill='black')
    out.paste(a,((out.width-a.width)//2,y+60));y+=a.height+79
out.crop((0,0,out.width,y)).save(base.parent/'figures/transfer5.png')
