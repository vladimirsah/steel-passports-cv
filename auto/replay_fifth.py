"""Fresh macOS Vision run. Use a new directory containing only <source number>.pdf."""
from pathlib import Path
import hashlib,json,sys
from run_fourth import run
from guard_ids import guarded
b=Path(__file__).parent/'fifth'
p=Path(sys.argv[1]).resolve()
def load(n):return json.loads((b/(n+'.json')).read_text())
for i,(url,h) in load('sources').items():
    assert hashlib.sha256((p/(i+'.pdf')).read_bytes()).hexdigest()==h
for k,(plant,r) in load('pages').items():
    run(p,[k.replace('-',':')+':'+str(r)])
    data=json.loads((p/(k+'.v4')).read_text())
    pair=[data['anchor'],guarded(p/(k+'.png'),data)[0]]
    out=json.dumps(pair,ensure_ascii=False,separators=(',',':')).encode()
    (p/(k+'.pair')).write_bytes(out)
    print(hashlib.sha256(out).hexdigest(),k,flush=True)
