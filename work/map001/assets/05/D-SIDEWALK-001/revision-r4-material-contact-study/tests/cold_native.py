from pathlib import Path
import sys,hashlib,json,os,subprocess,shutil
root,r,r5,assembly,out=map(lambda x:Path(x).resolve(),sys.argv[1:6])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pins=json.loads((assembly/'production/existing-source-pins.json').read_text())['existing_input_pins']
reg=json.loads((r5/'production/R5-physical-register.json').read_text())
def link(src,dst,pin=None):
 if pin:assert sha(src)==pin
 dst.parent.mkdir(exist_ok=True,parents=True);assert not dst.exists();os.link(src,dst)
for i,tag in enumerate(['one','independent/deep/two']):
 h=out/tag;h.mkdir(exist_ok=True,parents=True)
 (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Actual existing Civic sidewalk material study"\n[physics]\ncommon/physics_ticks_per_second=60\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for k,p in pins.items():link(root/p['relative_source'],h/k,p['sha256'])
 for t in ['Near','Far']:
  n='D-CURB-001-R5PairedCandidate-'+t+'.glb';link(r5/'production'/n,h/'curb-lip-r5'/n,reg['actual_native'][t]['R5_corrected_native_sha256'])
 for f in (r5/'production').glob('*'):
  if f.suffix in ['.tscn','.gd']:link(f,h/'curb-lip-r5'/f.name)
 for f in (r/'production').glob('*'):
  if f.suffix in ['.tscn','.gd','.tres']:link(f,h/'walk-surface-study'/f.name)
 # Rebuild the exact prior native gate from its retained R5/R4/R3 source.
 b=h/'prior-paired-native-gate.source';compose=r5/'tests/compose_native_r5_gate.py'
 rr=json.loads((r/'source/exact-input-register.json').read_text());assert sha(compose)==rr['prior_exact_native_gate_composer_sha256']
 r4=r5.parent/'r4-interior-mortar-study';r3=r5.parent/'r3-mortar-lip-study'
 subprocess.run(['python3',str(compose),str(r5),str(r4),str(r3),str(assembly),str(b)],check=True)
 assert sha(b)==rr['prior_exact_native_gate_sha256'];s=b.read_text()
 s=s.replace('res://curb-lip-r5/PF_Map001_CivicStreetMixed001_R5PairedPorts.tscn','res://walk-surface-study/PF_Map001_CivicStreetMixed001_R5WalkSurfaceStudy.tscn',1)
 ins=(r/'tests/native_material_gate.txt').read_text()
 assert ' var direct_candidate={}' in s
 s=s.replace(' var direct_candidate={}',ins+'\n var direct_candidate={}',1)
 s=s.replace('"original_controller_runs":controllers,','"original_controller_runs":controllers,"exact_material_scope":mat_report,',1)
 (h/'test.gd').write_text(s)
 for name,args in [('import',['--import']),('runtime',['--fixed-fps','60','--script','res://test.gd'])]:
  p=h/(name+'.log')
  with p.open('wb')as f:res=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(h),*args],stdout=f,stderr=subprocess.STDOUT,timeout=180)
  shutil.copyfile(p,r/f'evidence/host-{i+1}-{name}.log');log=p.read_text();print(tag,name,res.returncode,log[-800:],flush=True)
  if res.returncode or 'ERROR:' in log:
   if (h/'assembly-native-results.json').exists():shutil.copyfile(h/'assembly-native-results.json',r/f'evidence/host-{i+1}.json')
   raise RuntimeError('failed original gate or added exact material check')
 q=h/'assembly-native-results.json';shutil.copyfile(q,r/f'evidence/host-{i+1}.json');j=json.loads(q.read_text());assert j['status']=='PASS';print(j['passed'],j['exact_material_scope'],flush=True)
