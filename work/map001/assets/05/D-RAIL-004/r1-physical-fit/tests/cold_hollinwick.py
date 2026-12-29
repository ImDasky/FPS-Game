from pathlib import Path
import json,hashlib,subprocess,shutil,os,sys
r,foundation,donor,canonical,out=map(Path,sys.argv[1:6]);d=json.loads((r/'source/shared-dependencies.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(a,b):b.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(a,b)
def link(a,b):b.parent.mkdir(exist_ok=True,parents=True);os.link(a,b)
for i,n in enumerate(['short','distinct/deep/route/second-host']):
 h=out/n;h.mkdir(exist_ok=True,parents=True);(h/'textures').mkdir(exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 Hollinwick actual guide rail native fit"\nconfig/features=PackedStringArray("4.8", "GL Compatibility")\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for f in (r/'production').rglob('*'):
  if f.is_file():
   if f.suffix=='.glb':link(f,h/'hollinwick'/f.relative_to(r/'production'))
   else:cp(f,h/'hollinwick'/f.relative_to(r/'production'))
 cp(r/'source/shared-dependencies.json',h/'hollinwick/shared-dependencies.json');cp(r/'tests/verify_hollinwick.gd',h/'test.gd')
 for name,v in d['original_stock_dependency_register']['members'].items():
  p=foundation/name;assert sha(p)==v['sha256'];link(p,h/name)
 for name,v in d['original_stock_dependency_register']['native_host'].items():
  p=donor/name;assert sha(p)==v['sha256'];cp(p,h/name)
 for name,v in d['original_stock_dependency_register']['concrete_source_maps'].items():
  p=foundation/'textures'/name;assert sha(p)==v['sha256'];link(p,h/'textures'/name)
 for name,v in d['shared_zinc_maps'].items():
  p=r/'source/textures'/name;assert sha(p)==v['sha256'];link(p,h/'textures'/name)
 b=canonical.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==d['canonical_zinc_material']['git_blob'];cp(canonical,h/canonical.name)
 for label,opts in [('import',['--import']),('native',['--fixed-fps','60','--script','res://test.gd'])]:
  with open(h/(label+'.log'),'wb')as log:proc=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*opts],timeout=105,stdout=log,stderr=subprocess.STDOUT)
  log=(h/(label+'.log')).read_bytes()
  if proc.returncode or b'ERROR:'in log:print(log.decode(errors='replace')[-4500:]);sys.exit(1)
 data=json.loads((h/'hollinwick-qa.json').read_text());assert not data['failures'];cp(h/'hollinwick-qa.json',r/f'evidence/independent-native-host-{i+1}.json');print(i+1,data['passed'],data['grounded'],data['ticks'],data['original_stock_grade_support_rays'],flush=True)
