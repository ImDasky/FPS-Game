"""Two actual fresh native fixture roots, exact preserved R1 geometry, same stock receiver meshes and optional local material adapter. No modifications to the original source paths."""
from pathlib import Path
import hashlib,json,subprocess,shutil,os,sys
r1,r2,foundation,donor,readback,out=map(Path,sys.argv[1:7]);deps=json.loads((r1/'source/shared-dependency-register.json').read_text());receipt=json.loads((r1/'evidence/private-actual-source-and-primary-preview-retrieved.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
def cp(a,b):b.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(a,b)
def link(a,b):b.parent.mkdir(exist_ok=True,parents=True);os.link(a,b)
for i,n in enumerate(['short','independent/deep/urban-material-profile']):
 h=out/n;h.mkdir(exist_ok=True,parents=True);(h/'textures').mkdir(exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Briarmere R2 actual material-profile validation"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in (r1/'production').iterdir():
  if f.suffix=='.glb':
   q=readback/'production'/f.name;assert sha(q.read_bytes())==receipt['actual_complete_native_glbs']['production/'+f.name]['sha256'];link(q,h/'briarmere'/f.name)
  elif f.suffix in ('.tscn','.gd','.json'):cp(f,h/'briarmere'/f.name)
 for f in (r2/'production').rglob('*'):
  if f.is_file():cp(f,h/'briarmere'/f.relative_to(r2/'production'))
 cp(r2/'source/material-profile.json',h/'briarmere/material-profile.json');cp(r2/'tests/verify_briarmere_r2.gd',h/'test.gd')
 for name,v in deps['retained_original_stock_capsule']['actual_stock_game_members'].items():
  p=foundation/name;assert sha(p.read_bytes())==v['sha256'];link(p,h/name)
 for name,v in deps['shared_native_host'].items():
  p=donor/name;assert sha(p.read_bytes())==v['sha256'];cp(p,h/name)
 for name,v in deps['shared_photographic_texture_bodies'].items():
  p=foundation/'textures'/name;assert sha(p.read_bytes())==v['sha256'];link(p,h/'textures'/name)
 for label,opts in [('import',['--import']),('native',['--fixed-fps','60','--script','res://test.gd'])]:
  with open(h/(label+'.log'),'wb')as log:proc=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*opts],timeout=150,stdout=log,stderr=subprocess.STDOUT)
  log=(h/(label+'.log')).read_bytes()
  if proc.returncode or b'ERROR:'in log:print(log.decode(errors='replace')[-5000:]);sys.exit(1)
 data=json.loads((h/'briarmere-r2-qa.json').read_text());assert not data['failures'];cp(h/'briarmere-r2-qa.json',r2/f'evidence/independent-native-r2-host-{i+1}.json')
 print('actual_R2_host',i+1,data['passed'],data['actual_grounded_ticks'],data['actual_matched_receiver_surface_identity_count'],data['actual_receiver_adaptor_disabled_countercheck_surfaces'],flush=True)
