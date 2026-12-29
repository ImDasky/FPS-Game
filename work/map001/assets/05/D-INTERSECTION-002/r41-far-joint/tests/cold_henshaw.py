"""Import original stock and authored crossing in independent Godot projects, verify each pinned source, then exercise real game-owned controller and native contacts. API: asset folder, foundation folder, photographic maps folder, pinned originals, original road/pilot pins JSON, scratch/output folder."""
from pathlib import Path
import sys,subprocess,shutil,os,hashlib,json
a,base,maps,donor,roadpins,out=map(Path,sys.argv[1:7]);sha=lambda b:hashlib.sha256(b).hexdigest();blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
pins=json.loads(roadpins.read_text());pins.update(json.loads((a/'tests/connected-footway-donor-pins.json').read_text()))
for p,h in pins.items():assert blob((donor/p).read_bytes())==h,p
reg=json.loads((a/'production/Henshaw-original-physical-register.json').read_text())
def writefile(src,dst):
 dst.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(src,dst)
for i,sub in enumerate(['short','dev/gallery/nested/isolated']):
 h=out/sub;h.mkdir(exist_ok=True,parents=True);(h/'textures').mkdir(exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Henshaw standalone actual peers"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in sorted((a/'production').iterdir()):
  if f.is_file() and f.suffix in ('.gd','.glb','.tscn','.tres','.json'):writefile(f,h/'henshaw'/f.name)
 for slot,ids in reg['source_original_footway_pins'].items():
  for j,tier in enumerate(['Near','Far']):
   f=base/slot/'production'/(slot+'-'+tier+'.glb');assert sha(f.read_bytes())==ids[j];writefile(f,h/f.name)
 for p in pins:writefile(donor/p,h/p)
 for f in sorted(maps.glob('*.png')):
  if not f.name.startswith(('TEX_URB_Concrete_','Asphalt033_','TEX_URB_Curb_')):continue
  dst=h/'textures'/f.name
  if not dst.exists():os.link(f,dst)
 writefile(a/'tests/verify_henshaw.gd',h/'test.gd')
 for tag,args in [('cold-import',['--import']),('actual-native',['--fixed-fps','60','--script','res://test.gd'])]:
  q=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],timeout=220,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(h/(tag+'.log')).write_bytes(q.stdout)
  if q.returncode or b'ERROR:' in q.stdout:print(q.stdout.decode(errors='replace')[-3400:]);sys.exit(1)
 data=json.loads((h/'henshaw-qa.json').read_text());assert not data['failures'];writefile(h/'henshaw-qa.json',a/f'evidence/independent-native-host-{i+1}.json');print(i+1,data['passed'],data['source_tris'],data['physical_original_stock_seam_pairs'],data['genuine_floor_ticks'],data['total_physics_ticks'])
