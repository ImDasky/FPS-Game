"""Stage a new isolated receiver from the actual original and working R4 files. Refuse substituted scan bytes.
python stage.py R1_DIR R4_DIR EXACT_PLASTER_AND_COAT_HOST EXACT_CERAMIC_HOST NEW_HOST
No network, patch of a live map, or reliance on replacing donor source with lookalikes."""
from pathlib import Path
import hashlib,shutil,sys,json,os
r,d,d1,d2,h=map(Path,sys.argv[1:6]);h.mkdir(parents=True,exist_ok=False)
def copy(p,q,sha=None):
 b=p.read_bytes()
 if sha:assert hashlib.sha256(b).hexdigest()==sha,('Donor identity mismatch',p)
 q.parent.mkdir(parents=True,exist_ok=True)
 if p.suffix=='.png':
  try:os.link(p,q);return
  except OSError:pass
 q.write_bytes(b)
for name,rec in json.loads((r/'source/plaster.lock.json').read_text())['files'].items():
 n=rec['res']
 if not n.endswith('.import'):copy(d1/n,h/n,rec['sha256'])
p=Path('assets/map001/architecture/A-DOOR_FRAME-002')
for n,v in json.loads((r/'source/door-runtime.lock.json').read_text())['files'].items():
 if n.startswith('material/'):copy(d1/p/n,h/p/n,v['sha256'])
for f in json.loads((r/'source/source-file-recovery.json').read_text())['files']:
 n=Path('textures')/f['production'];copy(d2/n,h/n,f['sha256'])
mat='MAT_URB_Ceramic_Warm_001.tres';copy(d2/mat,h/mat,hashlib.sha256((r/'source/canonical-ceramic.tres').read_bytes()).hexdigest())
a=h/'assets/map001/architecture/A-INT-006'
for f in sorted((r/'native').glob('*.obj')):
 q=d/'native'/f.name;copy(q if q.exists() else f,a/f.name)
for q in sorted((d/'native').iterdir()):
 if q.suffix in ('.tres','.tscn','.import'):copy(q,a/q.name)
copy(d/'fixtures/project.fixture',h/'project.godot');copy(d/'fixtures/qa.gd',h/'qa.gd')
