"""Single-page entry point. Prints JSON. Needs macOS and Xcode command line tools."""
import argparse,json,tempfile
from pathlib import Path
from run_fourth import run
from guard_ids import guarded
parser=argparse.ArgumentParser()
parser.add_argument('pdf',type=Path)
parser.add_argument('page',type=int)
parser.add_argument('--rotate',type=int,choices=[0,-90,90,180],default=0)
parser.add_argument('--experimental',action='store_true')
args=parser.parse_args()
if args.page<1:parser.error('Page numbers start at 1')
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp);(p/'1.pdf').symlink_to(args.pdf.resolve(strict=True))
    run(p,[f'1:{args.page}:{args.rotate}'])
    k='1-'+str(args.page)
    frozen=json.loads((p/(k+'.v4')).read_text())
    obs,ident=guarded(p/(k+'.png'),frozen) if args.experimental else (frozen['anchor'],frozen['ids'])
    result=[]
    for i in sorted({z[4] for z in obs}|{int(r) for r in ident}):
        row={'row':i,'needs_review':True}
        for name,(v,x,y) in ident.get(str(i),{}).items():row[name]={'value':v,'center':[x,y]}
        for x,y,v,kind,j in obs:
            if i==j:row[kind]={'value':v,'center':[x,y]}
        result.append(row)
    print(json.dumps(dict(page=args.page,rotation=args.rotate,width=2350,experimental=args.experimental,rows=result),ensure_ascii=False,indent=2))
