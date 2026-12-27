"""Fresh offline verification project with original licensed stock files/signatures and signed original concrete;
do not mutate a shared receiver or vendor archives."""
from pathlib import Path
import hashlib,shutil,sys,json
r,host,concret=map(Path,sys.argv[1:4]);assert not host.exists();host.mkdir(parents=True)
def cp(a,b,h=None):
 if h:assert hashlib.sha256(a.read_bytes()).hexdigest()==h,a
 b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(a,b)
s=host/'assets/map001/architecture/A-FLOOR-001';m=host/'assets/map001/shared/materials/RowanParquet'
for p in (r/'native').iterdir():cp(p,s/p.name)
for p in (r/'material').iterdir():cp(p,m/p.name)
for e in json.loads((r/'stock/scan-provenance.json').read_text())['files']:
 if e['channel']!='Displacement':cp(r/'stock'/e['file'],m/e['file'],e['sha256'])
cp(concret/'MAT_URB_Concrete_Cast_001.tres',host/'MAT_URB_Concrete_Cast_001.tres')
for p in (concret/'textures').glob('*.png'):cp(p,host/'textures'/p.name)
cp(r/'fixtures/PF_URB_Rowan_Four_Seated_Bays_001.tscn',host/'fixture/four.tscn');cp(r/'fixtures/verify_native.gd',host/'verify_native.gd')
(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Rowan detached native verification"\nrun/main_scene="res://fixture/four.tscn"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n[physics]\ncommon/physics_ticks_per_second=60\n')
