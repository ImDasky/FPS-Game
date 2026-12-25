"""No third-party fetch or substitute source; original 7-file surface plus own checked-in text-native original geometry."""
from pathlib import Path
import hashlib,shutil,sys,json
s=Path(__file__).resolve().parent;h=Path(sys.argv[1]).resolve();old=Path(sys.argv[2]);assert not h.exists();h.mkdir(parents=True)
to=h/'assets/map001/architecture/A-WINDOW_FRAME-001';to.parent.mkdir(parents=True);shutil.copytree(s/'native',to)
for f in ((s/'fixtures').glob('*') if len(sys.argv)==6 else []):
 if f.is_file():
  dest=h/'WindowFixture'/f.name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy(f,dest)
for f in s.glob('qa*.gd'):
 if f.name!='qa_assembly.gd' or len(sys.argv)==6:shutil.copy(f,h/f.name)
shutil.copy(s/'project.fixture',h/'project.godot')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for name,entry in json.loads((s/'original-shared-coat.lock.json').read_text())['files'].items():
 orig=old/name;assert sha(orig)==entry['sha256'];dest=h/'assets/map001/architecture/A-DOOR_FRAME-002'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy(orig,dest)
if len(sys.argv)==6:
 import zipfile
 ap=Path(sys.argv[3])
 for f in json.loads((s/'previous-alcove.lock.json').read_text())['runtime']:
  rel=Path(f['path']).relative_to('source/native');src=ap/rel;assert sha(src)==f['sha256'];dst=h/'assets/map001/architecture/A-INT-003'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy(src,dst)
 for arc,lock in zip([Path(sys.argv[4]),Path(sys.argv[5])],['plaster.lock.json','concrete.lock.json']):
  item=json.loads((s/lock).read_text());assert sha(arc)==item['sha256']
  with zipfile.ZipFile(arc) as z:
   for key,q in item['files'].items():
    rel=key.removeprefix('production/') if isinstance(q,str) else q['res'];sig=q if isinstance(q,str) else q['sha256'];dst=h/rel;dst.parent.mkdir(parents=True,exist_ok=True)
    with z.open(key) as a,dst.open('xb') as b:shutil.copyfileobj(a,b)
    assert sha(dst)==sig
