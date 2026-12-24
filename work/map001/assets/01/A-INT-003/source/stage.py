"""Fresh native verification only. Refuse existing host, wrong donor or a modified door source. No network, secret or main writes."""
import sys,hashlib,json,shutil,zipfile
from pathlib import Path
s=Path(__file__).resolve().parent;r=Path(sys.argv[1]).resolve();assert not r.exists(),'host already present'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
r.mkdir(parents=True)
for arc,lockname in zip(map(Path,sys.argv[2:4]),['plaster.lock.json','concrete.lock.json']):
 q=json.loads((s/lockname).read_text());assert sha(arc)==q['sha256']
 with zipfile.ZipFile(arc) as z:
  for k,f in q['files'].items():
   if isinstance(f,str): name=k.removeprefix('production/');digest=f
   else:name=f['res'];digest=f['sha256']
   dest=r/name;dest.parent.mkdir(parents=True,exist_ok=True)
   with z.open(k) as a,dest.open('xb') as b:shutil.copyfileobj(a,b)
   assert sha(dest)==digest
dest=r/'assets/map001/architecture/A-INT-003';shutil.copytree(s/'native',dest)
shutil.copy(s/'project.fixture',r/'project.godot')
for f in s.glob('qa*.gd'):shutil.copy(f,r/f.name)
if len(sys.argv)>4:
 door=Path(sys.argv[4]);fd=s/'door-runtime.lock.json';assert fd.is_file();q=json.loads(fd.read_text());targ=r/'assets/map001/architecture/A-DOOR_FRAME-002';targ.mkdir(parents=True)
 for tail,ent in q['files'].items():
  inp=door/tail;assert sha(inp)==ent['sha256'],tail;dest=targ/tail;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy(inp,dest)
if (s/'fixtures').exists():shutil.copytree(s/'fixtures',r/'WallFixture')
