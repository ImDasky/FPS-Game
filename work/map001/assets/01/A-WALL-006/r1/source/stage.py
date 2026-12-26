"""Create a NEW isolated canonical Godot test host, no donor artwork substitution or writes upstream."""
from pathlib import Path
import sys,json,hashlib,shutil,os
r=Path(__file__).resolve().parents[1];h=Path(sys.argv[1]);d=Path(sys.argv[2]);assert not h.exists();h.mkdir(parents=True)
def cp(f,t,sha=None):
 b=f.read_bytes()
 if sha:assert hashlib.sha256(b).hexdigest()==sha,(f,'Expected exact shared material')
 t.parent.mkdir(parents=True,exist_ok=True)
 if f.suffix=='.png':
  try:os.link(f,t);return
  except OSError:pass
 t.write_bytes(b)
for n in ('plaster','concrete'):
 for k,v in json.loads((r/'source'/(n+'.lock.json')).read_text())['files'].items():
  n0=k.removeprefix('production/') if isinstance(v,str) else v['res'];sh=v if isinstance(v,str) else v['sha256']
  if n=='plaster' and n0.endswith('.import'):
   if (d/n0).is_file():cp(d/n0,h/n0) # Exact texture bytes required; existing host's random import UIDs preserved.
  else:cp(d/n0,h/n0,sh)
droot=Path('assets/map001/architecture/A-DOOR_FRAME-002')
for k,v in json.loads((r/'source/door-runtime.lock.json').read_text())['files'].items():
 if k.startswith('material/'):cp(d/droot/k,h/droot/k,v['sha256'])
shutil.copytree(r/'native',h/'assets/map001/architecture/A-WALL-006')
cp(r/'fixtures/project.fixture',h/'project.godot')
cp(r/'fixtures/PF_URB_JoinedWorkshopFrontages_006.tscn',h/'PF_URB_JoinedWorkshopFrontages_006.tscn')
if (r/'source/qa.gd').exists():cp(r/'source/qa.gd',h/'qa.gd')
