"""Stage into a new distinct test project. Reject substituted runtime material PNGs rather than silently recolouring."""
from pathlib import Path
import sys,json,os,hashlib,shutil
r=Path(__file__).resolve().parents[1];h,d=map(Path,sys.argv[1:3]);h.mkdir(exist_ok=False,parents=True)
def cp(a,b,s=None):
 data=a.read_bytes()
 if s:assert hashlib.sha256(data).hexdigest()==s,(a,'Shared source SHA mismatch')
 b.parent.mkdir(parents=True,exist_ok=True)
 if a.suffix=='.png':
  try:os.link(a,b);return
  except OSError:pass
 b.write_bytes(data)
for k,v in json.loads((r/'source/plaster.lock.json').read_text())['files'].items():
 n=k.removeprefix('production/');digest=v if isinstance(v,str) else v['sha256'];n=n if isinstance(v,str) else v['res']
 if n.endswith('.import'):
  if (d/n).exists():cp(d/n,h/n) # current receiver sidecar may be fresh; never overwrite upstream original UIDs
 else:cp(d/n,h/n,digest)
p=Path('assets/map001/architecture/A-DOOR_FRAME-002')
for k,v in json.loads((r/'source/door-runtime.lock.json').read_text())['files'].items():
 if k.startswith('material/'):cp(d/p/k,h/p/k,v['sha256'])
shutil.copytree(r/'native',h/'assets/map001/architecture/A-INT-005')
for f in sorted((r/'fixtures').glob('*')):
 if f.is_file():cp(f,h/('project.godot' if f.name=='project.fixture' else f.name))
if (r/'source/qa.gd').is_file():cp(r/'source/qa.gd',h/'qa.gd')
