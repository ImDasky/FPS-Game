from pathlib import Path
import json,hashlib,sys,os,shutil,subprocess
r,foundation,zinc,donor,profile,out=map(Path,sys.argv[1:7]);d=json.loads((profile/'source/shared-dependency-register.json').read_text());zd=json.loads((zinc/'source/shared-dependencies.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(a,b):b.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(a,b)
def link(a,b):b.parent.mkdir(exist_ok=True,parents=True);os.link(a,b)
for i,name in enumerate(['short','independent/second/deep']):
 h=out/name;h.mkdir(parents=True,exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Glenwick real cut stock receiver"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in (r/'production').iterdir():
  if f.suffix=='.glb':link(f,h/'glenwick'/f.name)
  elif f.suffix in ('.gd','.tscn','.json'):cp(f,h/'glenwick'/f.name)
 for name,p in d['retained_original_stock_capsule']['actual_stock_game_members'].items():
  body=foundation/name;assert sha(body)==p['sha256'];link(body,h/name)
 for name,p in d['shared_native_host'].items():
  body=donor/name;assert sha(body)==p['sha256'];cp(body,h/name)
 for name,p in d['shared_photographic_texture_bodies'].items():
  body=foundation/'textures'/name;assert sha(body)==p['sha256'];link(body,h/'textures'/name)
 for name,p in zd['shared_zinc_maps'].items():
  body=zinc/'source/textures'/name;assert sha(body)==p['sha256'];link(body,h/'textures'/name)
 mat=Path('world-recovery-3/work/hollinwick-independent-restaged-stock/native-host/MAT_URB_Zinc_Weathered_001.tres');b=mat.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==zd['canonical_zinc_material']['git_blob'];cp(mat,h/mat.name)
 cp(r/'tests/verify_glenwick_native.gd',h/'test.gd')
 for stage,args in [('import',['--import']),('native',['--fixed-fps','60','--script','res://test.gd'])]:
  with open(h/(stage+'.log'),'wb')as log:proc=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],timeout=150,stdout=log,stderr=subprocess.STDOUT)
  body=(h/(stage+'.log')).read_bytes()
  if b'ERROR:'in body or (stage=='import' and proc.returncode):print(body.decode(errors='replace')[-5000:]);sys.exit(1)
 report=json.loads((h/'glenwick-native-qa.json').read_text());cp(h/'glenwick-native-qa.json',r/f'evidence/independent-native-host-{i+1}.json');cp(h/'native.log',r/f'evidence/independent-native-host-{i+1}-native.txt');cp(h/'import.log',r/f'evidence/independent-native-host-{i+1}-import.txt');print(i+1,report['status'],report['passed'],report['failures'][:8],report['actual_grounded_ticks'],flush=True)
