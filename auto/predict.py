"""One PDF page, no labels. Requires macOS, clang, PyMuPDF, numpy and Pillow."""
import argparse,subprocess,tempfile,json
from pathlib import Path
import pymupdf
from PIL import Image,ImageDraw
from sparse import tight
from continuation import locate,scalar,tokens,read_value
from decimal import Decimal
from paired_read import pair_value

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf')
    parser.add_argument('--page',type=int,default=1)
    parser.add_argument('--overlay',type=Path,help='Optional PNG containing the original page and boxes')
    parser.add_argument('--rotate',type=int,choices=[0,-90,90,180],default=0,help='Clockwise rotation in degrees before OCR')
    args=parser.parse_args()
    if args.overlay and (args.overlay.exists() or args.overlay.suffix.lower()!='.png'):
        parser.error('Choose a new PNG path.')
    import run
    with tempfile.TemporaryDirectory() as work,pymupdf.open(args.pdf) as pdf:
        if not 1<=args.page<=len(pdf):parser.error('Page out of range')
        run.cache=d=Path(work)
        subprocess.run(['clang','-fobjc-arc','-framework','AppKit','-framework','Vision',str(Path(__file__).with_name('read.m')),'-o',str(d/'read')],check=True)
        page=pdf[args.page-1];scale=2350/(page.rect.height if abs(args.rotate)==90 else page.rect.width)
        img=d/'page.png'
        page.get_pixmap(matrix=pymupdf.Matrix(scale,scale).prerotate(args.rotate),colorspace=pymupdf.csGRAY).save(img)
        subprocess.run([str(d/'read'),str(img)],check=True)
        im=Image.open(img).convert('L')
        hits=json.load(open(str(img)+'.json'))
        fields,method=locate(im,hits)
        if not fields:
            retry=tight(im,d/'tight.png',d/'read')
            if retry:
                hits=retry
                fields,method=locate(im,hits)
                method+=' + tight'
        run.read_fields('doc',im,fields,'pred')
        parts=list(tokens(hits,*im.size))
        for i,f in enumerate(fields):
            f.pop('ocr')
            a=read_value(f['box'],parts)
            frag=json.loads((d/f'pred_doc_{i}.png.json').read_text())
            b=scalar(frag[0]['text']) if len(frag)==1 else None
            same=a and b and Decimal(a)==Decimal(b)
            pair=pair_value(f['box'],hits,*im.size)
            def display(z):
                if z is None:return 0
                return z if '.' in z else int(z)
            f.update(page=display(a),crop=display(b),pair=pair,
                     soft=display(a or b) if not pair and (not a or not b or same) else 0,
                     strict=display(a) if not pair and same else 0)
        if args.overlay:
            viz=im.convert('RGB');draw=ImageDraw.Draw(viz)
            for f in fields:draw.rectangle(f['box'],outline='#008783' if f['role']=='Y' else '#bb421d',width=3)
            viz.save(args.overlay)
        print(json.dumps(dict(page=args.page,size=im.size,method=method,fields=fields),indent=2))
if __name__=='__main__':main()
