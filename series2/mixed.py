from generate import layout,root
import random,subprocess
from PIL import Image
import os,sys
os.chdir(root)
for n in range(100,160):
    xs,y0,step=layout(n)
    sheet=Image.open(f'images/{n:04}_0.png').copy()
    modes=[1,2,3,5]*3
    random.Random(n+8932).shuffle(modes)
    for j,k in enumerate(modes):
        x,y=xs[j%2],y0+step*(j//2)
        box=x-96,y-28,x+96,y+28
        with Image.open(f'images/{n:04}_{k}.png') as im:sheet.paste(im.crop(box),box)
    sheet.save(f'images/{n:04}_6.png')
if '--generate-only' not in sys.argv:subprocess.run(['./reader',*sorted(map(str,(root/'images').glob('*_6.png')))],check=True)
