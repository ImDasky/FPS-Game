from pathlib import Path
import hashlib,sys,json,subprocess,shutil,os
r,foundation,donor,pins1,pins2,out=map(Path,sys.argv[1:7]);pins=json.loads(pins1.read_text());pins.update(json.loads(pins2.read_text()));sha=lambda b:hashlib.sha256(b).hexdigest();blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()
for n,h in pins.items():assert blob((donor/n).read_bytes())==h,n
reg=json.loads((r/'production/geometry-register.json').read_text())
def cp(a,b):b.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a,b)
for i,n in enumerate(['short','district/deeply/different/second-godot-root']):
 h=out/n;h.mkdir(parents=True,exist_ok=True);(h/'textures').mkdir(exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Briarmere actual connected original stock test"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in (r/'production').iterdir():
  if f.suffix in ('.gd','.tscn','.glb','.json','.tres'):cp(f,h/'briarmere'/f.name)
 for name,digest in reg['original_donor_sha256'].items():f=foundation/name;assert sha(f.read_bytes())==digest;cp(f,h/name)
 for n,d in pins.items():cp(donor/n,h/n)
 for f in (foundation/'textures').glob('*.png'):
  if f.name.startswith(('TEX_URB_Curb','TEX_URB_Concrete','Asphalt033')) and not (h/'textures'/f.name).exists():os.link(f,h/'textures'/f.name)
 cp(r/'tests/verify_briarmere.gd',h/'test.gd')
 for name,opts in [('import',['--import']),('native',['--fixed-fps','60','--script','res://test.gd'])]:
  
  with open(h/(name+'.log'),'wb')as log:proc=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*opts],timeout=150,stdout=log,stderr=subprocess.STDOUT)
  proc.stdout=(h/(name+'.log')).read_bytes()
  if proc.returncode or b'ERROR:' in proc.stdout:print(proc.stdout.decode(errors='replace')[-2700:]);sys.exit(1)
 data=json.loads((h/'briarmere-qa.json').read_text());assert not data['failures'];cp(h/'briarmere-qa.json',r/f'evidence/independent-native-host-{i+1}.json');print(i+1,data['passed'],data['actual_native_triangle_counts'],data['actual_grounded_ticks'],data['physical_controller_ticks'])
