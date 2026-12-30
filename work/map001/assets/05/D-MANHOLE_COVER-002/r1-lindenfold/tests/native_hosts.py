from pathlib import Path
import sys,shutil,json,os,hashlib,subprocess
r,orig,g,out=map(lambda p:Path(p).resolve(),sys.argv[1:5]);dep=json.loads((g/'source/shared-dependency-register.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def cp(a,b,h=None):
 assert a.is_file() and(not h or sha(a)==h),(a,h);b.parent.mkdir(exist_ok=True,parents=True)
 if b.exists():assert sha(a)==sha(b),(a,b);return
 # Never link transient imports, logs or .godot caches into a source location; only the read-only native inputs are reused.
 os.link(a,b)
for i,id in enumerate(['a','b/independent/location']):
 h=out/id;h.mkdir(parents=True,exist_ok=True)
 (h/'project.godot').write_text((orig/'project.godot').read_text().replace('Glenwick real cut stock receiver','Lindenfold original receiver'))
 for name,p in dep['actual_stock_existing_retained_source_capsule']['actual_stock_game_members'].items():cp(orig/name,h/name,p['sha256'])
 for name,p in dep['actual_exact_stock_native_resource_pins'].items():cp(orig/name,h/name,p['sha256'])
 for sub in ['textures','player']:
  for f in (orig/sub).iterdir():
   if f.is_file()and f.suffix not in ['.uid','.import']:cp(f,h/sub/f.name)
 for f in (r/'production').rglob('*'):
  if f.is_file():cp(f,h/'lindenfold'/f.relative_to(r/'production'))
 cp(r/'tests/verify_lindenfold_native.gd',h/'test.gd')
 for stage,args in [('import',['--import']),('runtime',['--fixed-fps','60','--script','res://test.gd'])]:
  with open(h/(stage+'.log'),'wb')as fd:
   ret=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],timeout=180,stdout=fd,stderr=subprocess.STDOUT)
  b=(h/(stage+'.log')).read_text();print(stage,'return',ret.returncode,b[-700:],flush=True)
  shutil.copyfile(h/(stage+'.log'),r/f'evidence/native-{i+1}-{stage}.log')
  if 'ERROR:' in b or ret.returncode:raise SystemExit(1)
 j=json.loads((h/'lindenfold-native-qa.json').read_text());assert j['status']=='PASS',j['failures'];shutil.copyfile(h/'lindenfold-native-qa.json',r/f'evidence/native-{i+1}.json');print(j['passed'],j['actual_grounded_ticks'],flush=True)
