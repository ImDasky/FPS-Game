"""Clean isolate. Install original source/photos by verified photographic hash; no forged original LFS archive,
download, mutation of existing receiving host or copies of real photographs into the frame source directory."""
from pathlib import Path
import sys,hashlib,json,os,shutil
w,original006,original_corner,don,h=map(Path,sys.argv[1:6]);assert not h.exists();h.mkdir(parents=True)
def cp(a,b,sha=None):
 assert a.is_file();payload=a.read_bytes()
 if sha:assert hashlib.sha256(payload).hexdigest()==sha,(a,sha)
 b.parent.mkdir(parents=True,exist_ok=True)
 if a.suffix=='.png':
  try:os.link(a,b);return
  except OSError:pass
 b.write_bytes(payload)
for n in ['plaster','concrete']:
 for k,d in json.loads((original_corner/(n+'.lock.json')).read_text())['files'].items():
  p=k.removeprefix('production/') if isinstance(d,str) else d['res'];hval=d if isinstance(d,str) else d['sha256']
  if not p.endswith('.import'):cp(don/p,h/p,hval)
p0=Path('assets/map001/architecture/A-DOOR_FRAME-002')
for p,e in json.loads((original006/'door-runtime.lock.json').read_text())['files'].items():
 if p.startswith('material/') and not p.endswith('.import'):cp(don/p0/p,h/p0/p,e['sha256'])
A=h/'assets/map001/architecture/A-WINDOW_FRAME-002'
for p in (w/'native').iterdir():
 if p.suffix in ('.obj','.tscn','.tres','.import','.gd'):cp(p,A/p.name)
cp(w/'fixtures/PF_Souter_In_Open_2m_Socket_002.tscn',h/'receiving/PF_Souter_In_Open_2m_Socket_002.tscn');cp(w/'fixtures/project.fixture',h/'project.godot');cp(w/'fixtures/qa.gd',h/'qa.gd')
