from pathlib import Path
import hashlib,sys,json,subprocess,shutil,os
r,foundation,maps,donor,pin1,pin2,out=map(Path,sys.argv[1:8]);pins=json.loads(pin1.read_text());pins.update(json.loads(pin2.read_text()));sha=lambda b:hashlib.sha256(b).hexdigest();blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()
for n,h in pins.items():assert blob((donor/n).read_bytes())==h,n
reg=json.loads((r/'production/Wrenwick-physical-register.json').read_text())
def cp(a,b):b.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(a,b)
for i,name in enumerate(['short','district/narrow/different/independent-host']):
 h=out/name;h.mkdir(parents=True,exist_ok=True);(h/'textures').mkdir(exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Wrenwick Actual Native Three Terminals"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in sorted((r/'production').iterdir()):
  if f.suffix in ('.gd','.tscn','.json','.glb','.tres'):cp(f,h/'wrenwick'/f.name)
 for id,ds in reg['source_original_mesh_sha'].items():
  for j,t in enumerate(['Near','Far']):
   f=foundation/id/'production'/f'{id}-{t}.glb';assert sha(f.read_bytes())==ds[j];cp(f,h/f.name)
 for n in pins:cp(donor/n,h/n)
 for f in maps.glob('*.png'):
  if f.name.startswith(('TEX_URB_Curb','TEX_URB_Concrete','Asphalt033')) and not (h/'textures'/f.name).exists():os.link(f,h/'textures'/f.name)
 cp(r/'tests/verify_wrenwick.gd',h/'test.gd')
 for tag,opts in [('cold-import',['--import']),('native',['--fixed-fps','60','--script','res://test.gd'])]:
  z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*opts],timeout=235,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(h/(tag+'.log')).write_bytes(z.stdout)
  if z.returncode or b'ERROR:' in z.stdout:print(z.stdout.decode(errors='replace')[-3200:]);sys.exit(1)
 data=json.loads((h/'wrenwick-qa.json').read_text());assert not data['failures'];cp(h/'wrenwick-qa.json',r/f'evidence/independent-native-host-{i+1}.json');print(i+1,data['passed'],data['actual_three_native_terminal_pairs'],data['actual_grounded_ticks'],data['actual_controller_ticks'])
