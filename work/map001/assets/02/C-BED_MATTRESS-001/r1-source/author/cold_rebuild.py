"""Recreate only new Mere outputs; verify the six borrowed Sella bytes before loading. Use a new root. Does not download or write Git."""
from pathlib import Path
import sys,hashlib,shutil,json,subprocess,os
r=Path(__file__).resolve().parents[1];t=Path(sys.argv[1]).resolve();donor=Path(sys.argv[2]).resolve()
if t.exists():raise SystemExit('Destination must not exist: '+str(t))
for n in ['author','proof','production','review']:(t/n).mkdir(parents=True,exist_ok=True)
for fn in ['geometry.py','finishes.py','native.py','meshkit.py','hydrate_shared_wood.py']:shutil.copyfile(r/'author'/fn,t/'author'/fn)
shutil.copyfile(r/'proof/shared-wood-dependencies.json',t/'proof/shared-wood-dependencies.json')
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
for n in ['geometry.py','finishes.py','native.py']:subprocess.run([sys.executable,'-B',str(t/'author'/n)],check=True,env=env)
subprocess.run([sys.executable,'-B',str(t/'author/hydrate_shared_wood.py'),str(donor),str(t/'production')],check=True,env=env)
shutil.copyfile(r/'production/validate_mere.gd',t/'production/validate_mere.gd')
res=[];source=r/'production/Map001/Props/C-BED_MATTRESS-001'
for p in sorted(source.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(r/'production');out=t/'production'/rel
 if p.suffix in {'.import','.uid'}:
  if p.name.endswith('.png.import'):shutil.copyfile(p,out)
  continue
 h=hashlib.sha256(p.read_bytes()).hexdigest();assert hashlib.sha256(out.read_bytes()).hexdigest()==h,rel
 res.append({'path':str(rel),'size':out.stat().st_size,'sha256':h})
assert (t/'production/project.godot').read_bytes()==(r/'production/project.godot').read_bytes()
(t/'proof/fresh-native-files.json').write_text(json.dumps({'scope':'All original ordinary engine-resource bytes reproduced from distributed editable source, no cached imports. Existing wood recipe source hashes separate.','files':res,'count':len(res),'total':sum(q['size']for q in res)},indent=2)+'\n')
print('FRESH_MERE',len(res),sum(q['size']for q in res))
