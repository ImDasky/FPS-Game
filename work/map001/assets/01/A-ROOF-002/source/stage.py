"""Create an isolated new Godot host. Extract only pinned, original authorized donor objects into it; never overwrite or upload."""
import hashlib,zipfile,sys,shutil,json
from pathlib import Path
p=Path(__file__).resolve().parent;root=Path(sys.argv[1]).resolve();arc=Path(sys.argv[2]);rel='assets/map001/architecture/A-ROOF-002'
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as s:
  for b in iter(lambda:s.read(1048576),b''):h.update(b)
 return h.hexdigest()
assert not root.exists(),'refusing existing host'
lock=json.loads((p/'shared-material.lock.json').read_text());assert sha(arc)==lock['sha256'],'wrong scan archive';root.mkdir(parents=True)
with zipfile.ZipFile(arc) as z:
 for name,d in lock['files'].items():
  o=root/name.removeprefix('production/');o.parent.mkdir(parents=True,exist_ok=True)
  with z.open(name) as s,o.open('xb') as t:shutil.copyfileobj(s,t)
  assert sha(o)==d
if len(sys.argv)>3:
 a=Path(sys.argv[3]);assert sha(a)=='5f7395fd7ec3b6370b2bed40b378ab7c48ade35e3d18a9316502a97b7b5b6d06'
 prefix='Game/map001/architecture/A-WALL-002/'
 with zipfile.ZipFile(a) as z:
  for n in ['A-WALL-002.tscn','A-WALL-002-Far.glb','A-WALL-002-Near.glb','A-WALL-002-Far.glb.import','A-WALL-002-Near.glb.import']:
   dest=root/(prefix+n).removeprefix('Game/');dest.parent.mkdir(parents=True,exist_ok=True)
   with z.open(prefix+n) as s,dest.open('xb') as t:shutil.copyfileobj(s,t)
if len(sys.argv)>3:shutil.copytree(p/'fixtures',root/'CopingFixture')
shutil.copytree(p/'native',root/rel);shutil.copy(p/'project.fixture',root/'project.godot')
for f in ['qa.gd','tangents.gd','actual_wall.gd','verify_scene.gd','qa_contact.gd']:
 if (p/f).exists():shutil.copy(p/f,root/f)
