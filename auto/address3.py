"""Third version. Retain the previous observation stream if present."""
import json,re,sys,subprocess
from pathlib import Path
from PIL import Image
from address import assign
from address2 import observations

def clean(hits):
    out=[]
    for hit in hits:
        s=hit['text'].strip()
        core=re.sub(r'^[^\w]+','',s).strip()
        if re.match(r'(?i)^(?:y\.?s|u?t\.?s|yield|tensile|r[eе][hl]|rm|rp0)\b',core):
            s=core
        out.append(dict(hit,text=s))
    return out

def detect(im,hits):
    m,o=observations(im,hits)
    if o:return m,o
    return 'clean',observations(im,clean(hits))[1]

def windows(w,h):
    # Overlap vertically. Keep rows from the same observation pass.
    for y in sorted(set(min(t,max(0,h-1000)) for t in range(0,h,800))):
        for x in [0,w-w//2,w//4]:
            yield x,y,x+w//2,min(y+1000,h)

def run(p,reader):
    im=Image.open(p).convert('L');w,h=im.size
    def ocr(path):
        dest=Path(str(path)+'.json')
        if not dest.exists():subprocess.run([str(reader),str(path)],check=True)
        return json.load(open(dest))
    hits=ocr(p)
    base,orig=observations(im,hits)
    m,o=(base,orig) if orig else detect(im,hits)
    if not orig:
        alternatives=[]
        for i,box in enumerate(windows(w,h)):
            tile=p.with_name(p.stem+'-tile'+str(i)+'.png')
            l,t,r,b=box
            if not tile.exists():im.crop(box).resize((2*(r-l),2*(b-t))).save(tile)
            regions=[dict(z,x=(l+z['x']*(r-l))/w,y=(t+z['y']*(b-t))/h,w=z['w']*(r-l)/w,h=z['h']*(b-t)/h) for z in ocr(tile)]
            # Only tiles with plausible tensile-test headings.
            if not any(re.search(r'ys|yield|tensile|текуч|сопрот|r[eе]h|\brm\b',z['text'],re.I) for z in regions):continue
            _,obs=observations(im,clean(regions))
            if obs:alternatives.append(obs)
        def rank(obs):
            pairs={r for x,y,v,c,r in obs if c=='Y'} & {r for x,y,v,c,r in obs if c=='T'}
            return len(pairs),-len(obs)+2*len(pairs)
        if alternatives:
            alt=max(alternatives,key=rank)
            if not o or (rank(alt)>rank(o) and all(any(a[3:]==z[3:] and a[2]==z[2] and abs(a[1]-z[1])<12 and abs(a[0]-z[0])<30 for a in alt) for z in o)):
                m,o='tile',alt
    return {'v2':orig,'v3':o,'method':m if o else 'none','clean':observations(im,clean(hits))[1] if not orig else orig}
if __name__=='__main__':
    cache=Path(sys.argv[1])
    for key in sys.argv[2:]:
        data=run(cache/(key+'.png'),cache/'read')
        (cache/(key+'.v3')).write_text(json.dumps(data))
