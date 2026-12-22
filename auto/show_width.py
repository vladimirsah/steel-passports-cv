"""Show both algorithms on the same scan with matched scale."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).parent
a=json.load(open(base/'decimal/results.json'))['6201']
out=Image.new('RGB',(1260,440),'white')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',38)
for i,(mode,title) in enumerate([('v5','а) Исходные границы'),('v6','б) После уточнения')]):
    im=Image.open(Path(sys.argv[1])/'6201.png').convert('RGB')
    d=ImageDraw.Draw(im)
    for f in a[mode]['fields']:
        d.rectangle(f['box'],outline='#00756b' if f['role']=='Y' else '#aa3e25',width=2)
    ImageDraw.Draw(out).text((630*i+28,3),title,font=font,fill='black')
    out.paste(im.crop((178,1898,589,2151)).resize((609,375)),(630*i+10,60))
out.save(base.parent/'figures/width.png')
