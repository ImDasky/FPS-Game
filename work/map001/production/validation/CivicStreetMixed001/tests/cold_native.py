from pathlib import Path
import sys,hashlib,json,os,shutil,subprocess
root,a,out=map(lambda p:Path(p).resolve(),sys.argv[1:4]);d=json.loads((a/'production/existing-source-pins.json').read_text())['existing_input_pins'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def link(src,p,expected=None):
 if expected:assert sha(src)==expected
 p.parent.mkdir(exist_ok=True,parents=True);assert not p.exists();os.link(src,p)
for i,name in enumerate(['cold-one','independent/deep/cold-two']):
 h=out/name;h.mkdir(parents=True,exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Actual Civic Street Interoperability"\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for n,p in d.items():link(root/p['relative_source'],h/n,p['sha256'])
 link(a/'production/PF_Map001_CivicStreetMixed001.tscn',h/'assembly/PF_Map001_CivicStreetMixed001.tscn');link(a/'tests/verify_native.gd',h/'test.gd')
 for tag,args in [('import',['--import']),('runtime',['--fixed-fps','60','--script','res://test.gd'])]:
  p=h/(tag+'.log')
  with p.open('wb')as fd:k=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],stdout=fd,stderr=subprocess.STDOUT,timeout=170)
  log=p.read_text();shutil.copyfile(p,a/f'evidence/host-{i+1}-{tag}.log');print(tag,k.returncode,log[-500:],flush=True)
  if k.returncode or 'ERROR:'in log:
   q=h/'assembly-native-results.json'
   if q.exists():shutil.copyfile(q,a/f'evidence/host-{i+1}.json')
   sys.exit(1)
 q=h/'assembly-native-results.json';shutil.copyfile(q,a/f'evidence/host-{i+1}.json');j=json.loads(q.read_text());assert j['status']=='PASS';print(j,flush=True)
