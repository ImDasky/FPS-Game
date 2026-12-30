"""Two independently nested clean actual stock/native roots. Shared optional municipal profile exact existing published resource bytes, no duplicate donor files in asset archive."""
from pathlib import Path
import sys,json,hashlib,subprocess,os,shutil
r1,r,foundation,donor,profile,out=map(Path,sys.argv[1:7]);dep=json.loads((r1/'source/shared-dependency-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(a,b):b.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(a,b)
def link(a,b):b.parent.mkdir(exist_ok=True,parents=True);os.link(a,b)
for i,name in enumerate(['short','oblique/independent/second-root']):
 h=out/name;h.mkdir(exist_ok=True,parents=True);(h/'textures').mkdir(exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Redmarsh R2 precise mortar toe"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in (r1/'production').iterdir():
  if f.suffix=='.glb':link(f,h/'redmarsh'/f.name)
  elif f.suffix in ('.gd','.tscn','.json','.tres'):cp(f,h/'redmarsh'/f.name)
 for f in (r/'production').iterdir():
  if f.suffix=='.glb':link(f,h/'redmarsh_r2'/f.name)
  elif f.suffix in ('.gd','.tscn','.json','.tres'):cp(f,h/'redmarsh_r2'/f.name)
 for n,v in dep['retained_original_stock_capsule']['actual_stock_game_members'].items():
  p=foundation/n;assert sha(p)==v['sha256'];link(p,h/n)
 for n,v in dep['shared_native_host'].items():
  p=donor/n;assert sha(p)==v['sha256'];cp(p,h/n)
 for n,v in dep['shared_photographic_texture_bodies'].items():
  p=foundation/'textures'/n;assert sha(p)==v['sha256'];link(p,h/'textures'/n)
 for n,v in dep['shared_optional_neutral_profile']['actual_live_branch_ordinary_resource_readback_pins'].items():
  p=profile/'source/material-profile.json'if n=='material-profile.json'else profile/'production/materials'/n;assert sha(p)==v['sha256'];cp(p,h/'shared_briarmere_r21'/n)
 cp(r/'tests/verify_redmarsh_r2.gd',h/'test.gd')
 for label,opts in [('import',['--import']),('native',['--fixed-fps','60','--script','res://test.gd'])]:
  with open(h/(label+'.log'),'wb')as log:proc=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*opts],timeout=150,stdout=log,stderr=subprocess.STDOUT)
  log=(h/(label+'.log')).read_bytes()
  if b'ERROR:'in log or ('import'==label and proc.returncode):print(log.decode(errors='replace')[-6000:]);sys.exit(1)
 data=json.loads((h/'redmarsh-r2-qa.json').read_text())
 cp(h/'redmarsh-r2-qa.json',r/f'evidence/independent-native-host-{i+1}.json');cp(h/'import.log',r/f'evidence/independent-native-host-{i+1}-import.txt');cp(h/'native.log',r/f'evidence/independent-native-host-{i+1}-native.txt');print(i+1,data['status'],data['passed'],data['failures'][:12],data['actual_grounded_ticks'],data['raw_exact_station_hits'],flush=True)
