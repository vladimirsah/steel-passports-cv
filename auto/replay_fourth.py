"""Re-render the locked subset on macOS with fresh Vision output."""
import tempfile,sys,json,hashlib
from pathlib import Path
from run_fourth import run
b=Path(__file__).resolve().parent/'fourth'
def load(s):return json.loads((b/(s+'.json')).read_text())
rot={k:r for k,r,h,t in (s.split() for s in (b/'sealed').read_text().splitlines())}
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    for k,(url,h) in load('sources').items():
        file=Path(sys.argv[1]).resolve()/(k+'.pdf')
        assert hashlib.sha256(file.read_bytes()).hexdigest()==h
        (p/file.name).symlink_to(file)
    for k,d in load('out').items():
        run(p,[k.replace('-',':')+':'+rot[k]])
        assert json.loads((p/(k+'.v4')).read_text())==d,k
        print(k,'OK',flush=True)
    from guard_ids import batch
    from split_ids import analyze
    from id_grid import grid
    a=load('out')
    assert json.loads(json.dumps(batch(p,a)))==load('final')
    assert {k:list(analyze(p/(k+'.png'),v)) for k,v in a.items()}==load('post')
    assert {k:list(grid(v)) if v['anchor'] else load('post')[k] for k,v in a.items()}==load('grid')
    print('Exploratory outputs OK')
