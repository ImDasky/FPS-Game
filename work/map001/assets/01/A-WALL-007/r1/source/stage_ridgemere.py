"""Stage verified original project finishes plus this asset in a clean, independently named Godot project."""
from pathlib import Path
import hashlib,shutil,json,sys,os
w,root,locks,glass,h=map(Path,sys.argv[1:]);assert not h.exists();h.mkdir(parents=True)
def copy(a,b,sha=None):
 assert a.is_file(),a
 if sha:assert hashlib.sha256(a.read_bytes()).hexdigest()==sha,(a,sha)
 b.parent.mkdir(exist_ok=True,parents=True)
 if a.suffix in ('.png','.obj','.jpg'):
  try:os.link(a,b);return
  except OSError:pass
 shutil.copyfile(a,b)
for name in ['plaster','concrete']:
 for k,doc in json.loads((locks/(name+'.lock.json')).read_text())['files'].items():
  p=k.removeprefix('production/') if isinstance(doc,str) else doc['res'];sha=doc if isinstance(doc,str) else doc['sha256']
  if p.endswith('.import'):continue
  copy(root/p,h/p,sha)
door=json.loads((locks/'door-runtime.lock.json').read_text())['files']
for p in (root/'assets/map001/architecture/A-DOOR_FRAME-002/material').iterdir():
 if p.name.endswith('.import'):continue
 key=next(k for k in door if k.endswith('material/'+p.name));copy(p,h/'assets/map001/architecture/A-DOOR_FRAME-002/material'/p.name,door[key]['sha256'])
copy(glass,h/'assets/map001/architecture/A-WALL-006'/glass.name)
for p in (w/'native').iterdir():copy(p,h/'assets/map001/architecture/A-WALL-007'/p.name)
for p in (w/'fixtures').iterdir():copy(p,h/('project.godot' if p.name=='project.fixture' else p.name))
