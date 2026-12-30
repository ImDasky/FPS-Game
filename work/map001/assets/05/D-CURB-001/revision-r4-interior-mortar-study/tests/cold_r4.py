from pathlib import Path
import sys,hashlib,json,os,shutil,subprocess
root,r,r3,a,out=map(lambda p:Path(p).resolve(),sys.argv[1:6]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();q=json.loads((r3/'source/existing-assembly-dependency.json').read_text());pin=a/'production/existing-source-pins.json';assert sha(pin)==q['existing_source_pins_sha256'];d=json.loads(pin.read_text())['existing_input_pins'];reg=json.loads((r/'production/R4-physical-register.json').read_text())
def link(src,p,expected=None):
 if expected:assert sha(src)==expected
 p.parent.mkdir(exist_ok=True,parents=True);assert not p.exists();os.link(src,p)
for i,name in enumerate(['cold-one','independent/deep/cold-two']):
 h=out/name;h.mkdir(parents=True,exist_ok=True);(h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Actual original interior curb lip candidate"\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for n,p in d.items():link(root/p['relative_source'],h/n,p['sha256'])
 for t in ['Near','Far']:
  n='D-CURB-001-R4InteriorCandidate-'+t+'.glb';link(r/'production'/n,h/'curb-lip-r4'/n,reg['actual_native'][t]['R4_corrected_native_sha256'])
 for f in (r/'production').glob('*'):
  if f.suffix in ['.tscn','.gd']:link(f,h/'curb-lip-r4'/f.name)
 subprocess.run(['python3',str(r/'tests/compose_native_r4_gate.py'),str(r),str(r3),str(a),str(h/'test.gd')],check=True)
 for tag,args in [('import',['--import']),('runtime',['--fixed-fps','60','--script','res://test.gd'])]:
  p=h/(tag+'.log')
  with p.open('wb')as fd:k=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],stdout=fd,stderr=subprocess.STDOUT,timeout=180)
  log=p.read_text();shutil.copyfile(p,r/f'evidence/host-{i+1}-{tag}.log');print(tag,k.returncode,log[-500:],flush=True)
  if k.returncode or 'ERROR:'in log:
   q=h/'assembly-native-results.json'
   if q.exists():shutil.copyfile(q,r/f'evidence/host-{i+1}.json')
   sys.exit(1)
 p=h/'assembly-native-results.json';shutil.copyfile(p,r/f'evidence/host-{i+1}.json');j=json.loads(p.read_text());assert j['status']=='PASS';print(j,flush=True)
