"""Rebuild R2.3 + optional Distant from the distributed editable ordinary files, not caches. Optionally restore the published Godot import policies into the clean native host."""
from pathlib import Path
import sys,shutil,subprocess,json,os,hashlib
ROOT=Path(__file__).resolve().parents[1];DST=Path(sys.argv[1]).resolve()
if DST.exists():raise SystemExit('Supply a fresh empty destination that does not exist.')
DST.mkdir(parents=True);(DST/'author').mkdir();(DST/'proof').mkdir()
for n in ['geometry.py','surfaces.py','native.py','distant.py']:shutil.copyfile(ROOT/'author'/n,DST/'author'/n)
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
for n in ['geometry.py','surfaces.py','native.py','distant.py']:subprocess.run([sys.executable,'-B',str(DST/'author'/n)],check=True,env=env)
s=ROOT/'production';d=DST/'production';r=[]
for p in sorted((s/'Map001/Props/C-TABLE-004').rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(s);dest=d/rel
 if p.suffix in ['.import','.uid']:shutil.copyfile(p,dest);continue
 if hashlib.sha256(p.read_bytes()).digest()!=hashlib.sha256(dest.read_bytes()).digest():raise ValueError('Mismatch: '+str(rel))
 r.append({'path':str(rel),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
assert s.joinpath('project.godot').read_bytes()==d.joinpath('project.godot').read_bytes()
shutil.copyfile(s/'verify_tressa_r21.gd',d/'verify_tressa_r21.gd');(DST/'proof/native-files-regenerated.json').write_text(json.dumps({'scope':'Ordinary generated native outputs only, excluding imported .godot caches. Import policies copied from distributed sidecars, not claimed generated.','outputs':r,'true_native':len(r),'total_bytes':sum(x['bytes'] for x in r)},indent=2)+'\n');print('REBUILD_NATIVE_FILES',len(r),sum(x['bytes'] for x in r))
