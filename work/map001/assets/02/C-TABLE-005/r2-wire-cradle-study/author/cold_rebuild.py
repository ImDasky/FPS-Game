"""Recreate original Elsen native artifacts from editable source in a previously empty folder; dependency bytes obtained only from verified project donors. Abort on differences; not a Git operation, does not fetch new material."""
from pathlib import Path
import shutil,sys,os,subprocess,hashlib,json
r=Path(__file__).resolve().parents[1];target=Path(sys.argv[1]).resolve();original=Path(sys.argv[2]).resolve()
if target.exists():raise SystemExit('Destination must not exist')
for d in ['author','proof','production','previews']:(target/d).mkdir(exist_ok=True,parents=True)
for s in ['meshkit.py','geometry.py','wire_cradle.py','finish.py','native.py','hydrate_shared_finishes.py']:shutil.copyfile(r/'author'/s,target/'author'/s)
shutil.copyfile(r/'proof/shared-finishes.json',target/'proof/shared-finishes.json')
env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1'}
for s in ['geometry.py','finish.py','native.py']:subprocess.run([sys.executable,'-B',str(target/'author'/s)],env=env,check=True)
subprocess.run([sys.executable,'-B',str(target/'author/hydrate_shared_finishes.py'),str(original),str(target/'production')],env=env,check=True)
for u in ['verify_elsen.gd']:shutil.copyfile(r/'production'/u,target/'production'/u)
top=r/'production/Map001/Props/C-TABLE-005';out=target/'production/Map001/Props/C-TABLE-005';records=[]
for p in sorted(top.rglob('*')):
 if not p.is_file():continue
 q=out/p.relative_to(top)
 if p.name.endswith('.import'):
  if p.name.endswith('.png.import'):shutil.copyfile(p,q)
  continue
 if p.name.endswith('.uid'):continue
 b=p.read_bytes();assert q.read_bytes()==b,p.relative_to(top)
 records.append({'path':str(q.relative_to(target)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
assert (r/'production/project.godot').read_bytes()==(target/'production/project.godot').read_bytes()
doc={'scope':'Actual authored worktop/trestles/finishes and engine-native Prefab/mat recreated off a previously empty folder. Each of the 13 project donor materials/textures enforced separately. No native game pixels or LFS publication asserted.','count':len(records),'total':sum(e['bytes']for e in records),'files':records}
(target/'proof/exact-native-file-audit.json').write_text(json.dumps(doc,indent=2)+'\n');print('EXACT_ELSEN_REBUILD',len(records),doc['total'])
