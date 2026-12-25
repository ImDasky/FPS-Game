"""Stage into a new empty receiving project; verify original donor identities. A production import
uses the same resources/paths in the actual game. No donor pixel is generated or changed."""
from pathlib import Path
import json,hashlib,sys,shutil
src=Path(__file__).resolve().parent;h=Path(sys.argv[1]).resolve();donor=Path(sys.argv[2]).resolve();assert not h.exists(),h
def cp(f,o,sha=None):
 b=f.read_bytes()
 if sha:assert hashlib.sha256(b).hexdigest()==sha,(f,sha)
 o.parent.mkdir(parents=True,exist_ok=True);o.write_bytes(b)
for n in ('concrete','plaster'):
 for k,v in json.loads((src/(n+'.lock.json')).read_text())['files'].items():
  r=k.removeprefix('production/') if isinstance(v,str) else v['res'];sha=v if isinstance(v,str) else v['sha256'];cp(donor/r,h/r,sha)
dr='assets/map001/architecture/A-DOOR_FRAME-002'
for k,v in json.loads((src/'door-runtime.lock.json').read_text())['files'].items():cp(donor/dr/k,h/dr/k,v['sha256'])
tar=h/'assets/map001/architecture/A-BALCONY-002';shutil.copytree(src/'native',tar,ignore=shutil.ignore_patterns('*.uid'))
shutil.copytree(src/'fixtures',h/'LoggiaFixture');cp(src/'project.fixture',h/'project.godot')
for f in src.glob('qa*.gd'):cp(f,h/f.name)
