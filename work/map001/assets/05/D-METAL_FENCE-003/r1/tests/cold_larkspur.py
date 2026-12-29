from pathlib import Path
import sys,json,hashlib,subprocess,shutil,os
r,stock,maps,donor,pin1,pin2,out=map(Path,sys.argv[1:8]);pins=json.loads(pin1.read_text());pins.update(json.loads(pin2.read_text()));blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()
for p,h in pins.items():assert blob((donor/p).read_bytes())==h
zinc=json.loads((r/'evidence/exact-original-zinc-map-rebuild.json').read_text())
def cp(a,b):b.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a,b)
for i,n in enumerate(['short','other/deeply/nested/larkspur-native']):
 h=out/n;h.mkdir(exist_ok=True,parents=True);(h/'textures').mkdir(exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Larkspur Actual Physical Source"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in (r/'production').rglob('*'):
  if f.is_file()and f.suffix in('.tscn','.gd','.glb','.json','.tres','.gdshader','.gdshaderinc'):cp(f,h/'larkspur'/f.relative_to(r/'production'))
 for f in stock.glob('*.glb'):cp(f,h/f.name)
 for p in pins:cp(donor/p,h/p)
 # Only the original sidewalk scene's actual concrete photos needed. Curb/road original scripts may remain in pinned host but are not instantiated.
 for f in maps.glob('*.png'):
  if f.name.startswith(('TEX_URB_Concrete','TEX_URB_Curb','Asphalt033'))and not(h/'textures'/f.name).exists():os.link(f,h/'textures'/f.name)
 for n,v in zinc.items():
  f=r/'donors/zinc/maps'/n;assert blob(f.read_bytes())==v['canonical_git_blob'];cp(f,h/'textures'/n)
 cp(r/'tests/verify_larkspur.gd',h/'test.gd')
 for label,opts in [('import',['--import']),('native',['--fixed-fps','60','--script','res://test.gd'])]:
  p=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*opts],timeout=210,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);(h/(label+'.log')).write_bytes(p.stdout)
  if p.returncode or b'ERROR:'in p.stdout:print(p.stdout.decode(errors='replace')[-2200:]);sys.exit(1)
 data=json.loads((h/'larkspur-qa.json').read_text());assert not data['failures'];cp(h/'larkspur-qa.json',r/f'evidence/independent-native-host-{i+1}.json');print(i+1,data['passed'],data['seated_original_stock_grade_rays'],data['actual_grounded'],data['ticks'])
