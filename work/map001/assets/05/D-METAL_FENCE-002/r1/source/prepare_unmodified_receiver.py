"""Portable cold-standalone proof stager. Requires real world-source dependency files and genuine LFS materialization. Resolves by each required *original byte hash*, never by a preview or just a same-name stub."""
from pathlib import Path
import argparse,hashlib,json,shutil
p=argparse.ArgumentParser();p.add_argument('--asset',required=True,type=Path);p.add_argument('--target',required=True,type=Path);p.add_argument('--foundation',type=Path,nargs='+',required=True,help='One or more approved local roots containing the exact source files inventoried in evidence/verified-optical-and-pavement-inputs.json');a=p.parse_args();root=a.asset.resolve();t=a.target.resolve()
if (t/'project.godot').exists():raise SystemExit('Choose a fresh validation directory, not an existing game.')
t.mkdir(exist_ok=True,parents=True);rules=json.loads((root/'evidence/verified-optical-and-pavement-inputs.json').read_text());cache={}
def sha(f):
 key=(f.stat().st_dev,f.stat().st_ino)
 if key not in cache:cache[key]=hashlib.sha256(f.read_bytes()).hexdigest()
 return cache[key]
byname={}
for src in a.foundation:
 for f in src.rglob('*'):
  if f.is_file()and not '.godot' in f.parts:byname.setdefault(f.name,[]).append(f)
for item in rules['actual_original_files']:
 rel=item['runtime_path'];expect=item['sha256'];opts=[f for f in byname.get(Path(rel).name,[])if f.stat().st_size==item['bytes'] and sha(f)==expect]
 if not opts:raise SystemExit('Missing original '+rel+' '+expect+'; a screenshot/hash receipt does not substitute.')
 d=t/rel;d.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(opts[0],d);assert sha(d)==expect
d=t/'lydford';d.mkdir(exist_ok=True)
for f in (root/'production').iterdir():
 if f.suffix not in ['.tscn','.glb','.import','.gd','.uid','.json']:continue
 shutil.copy2(f,d/f.name)
for tier in ['Near','Far']:
 gl=d/('LydfordCourt-'+tier+'.glb');rep=json.loads((d/'geometry-register.json').read_text())['tiers'][tier]
 if not gl.exists()or sha(gl)!=rep['sha256']:raise SystemExit('Materialize the genuine native GLB (or execute the actual recipe first): '+str(gl.name))
for f in (root/'tests').glob('*.gd'):shutil.copy2(f,t/f.name)
(t/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Lydford exact cold donor proof"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
print('Staged genuine hashed donors',len(rules['actual_original_files']),'and the two actual unmodified GLBs.')
