"""Stage into a NEW, isolated test host with original donor resources.
Usage: python stage.py NEW_HOST EXISTING_GODOT_PROJECT_WITH_RECEIVERS [--joined].
Omit --joined for the asset alone. No download, existing-project writes or substitute textures."""
from pathlib import Path
import sys,json,hashlib,shutil
a=Path(__file__).resolve().parents[1];h=Path(sys.argv[1]).resolve();donor=Path(sys.argv[2]).resolve();joined='--joined' in sys.argv[3:];assert not h.exists(),h;h.mkdir(parents=True)
def cp(f,dst,sha=None):
 b=f.read_bytes()
 if sha: assert hashlib.sha256(b).hexdigest()==sha,(f,'wrong donor')
 dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
for _,v in json.loads((a/'source/plaster.lock.json').read_text())['files'].items():
 rel=v['res']
 if rel.endswith('.import'):continue
 cp(donor/rel,h/rel,v['sha256'])
for im in (h/'textures').glob('*.png'):
 rel=im.relative_to(h);s=donor/(str(rel)+'.import')
 if s.is_file():cp(s,h/(str(rel)+'.import'))
pkg=Path('assets/map001/architecture')
shutil.copytree(a/'native',h/pkg/'A-INT-004')
cp(a/'fixtures/project.fixture',h/'project.godot')
if joined:
 for rid in ('A-INT-003','A-CORNER-002'):
  q=donor/pkg/rid;assert q.is_dir(),q;shutil.copytree(q,h/pkg/rid,ignore=shutil.ignore_patterns('.godot','*.uid'))
 cp(donor/'MAT_URB_Concrete_Cast_001.tres',h/'MAT_URB_Concrete_Cast_001.tres')
 for f in (donor/'textures').glob('TEX_URB_Concrete_Cast_001*'):cp(f,h/'textures'/f.name)
 cp(a/'fixtures/PF_URB_Exhibition_Return_Three_Bays_004.tscn',h/'PF_URB_Exhibition_Return_Three_Bays_004.tscn')
 cp(a/'source/qa.gd',h/'qa.gd')
