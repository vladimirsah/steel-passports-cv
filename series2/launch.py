import os,sys,time,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from experiment import run
os.chdir(root)
for n in range(10 if sys.argv[1]=='model' else 100):
    while not Path(f'images/{n:04}.json').exists():time.sleep(.5)
    files=sorted(Path('images').glob(f'{n:04}_*.png'))
    assert len(files)==6
    if sys.argv[1]=='model':
        for f in files:run(f)
    else:subprocess.run(['./reader',*files],check=True)
