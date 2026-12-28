"""Install exact registered source files only in a detached test project. No external writes, no game-map mutation."""
from pathlib import Path
import sys,json,os,shutil,hashlib
w,don,locks,h=map(Path,sys.argv[1:5]);assert not h.exists();h.mkdir(parents=True)
def cp(a,b,ch=None):
 assert a.is_file(),a
 if ch:assert hashlib.sha256(a.read_bytes()).hexdigest()==ch
 b.parent.mkdir(parents=True,exist_ok=True)
 if a.suffix in ('.obj','.png','.jpg','.res'):
  try:os.link(a,b);return
  except OSError:pass
 shutil.copyfile(a,b)
for nm in ['concrete','plaster']:
 for k,d in json.loads((locks/(nm+'.lock.json')).read_text())['files'].items():
  p=k.removeprefix('production/') if isinstance(d,str) else d['res'];sha=d if isinstance(d,str) else d['sha256']
  if not p.endswith('.import'):cp(don/p,h/p,sha)
a=h/'assets/map001/architecture/A-WALL-005'
for p in (w/'native').iterdir():cp(p,a/p.name)
for p in (w/'material').iterdir():
 if not p.name.startswith('TEX_URB_Sablewick_RegisteredHeight16'):cp(p,a/'material'/p.name)
for p in (w/'fixtures').iterdir():cp(p,h/('project.godot' if p.name=='project.fixture' else p.name))
