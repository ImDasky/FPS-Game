"""Exact original native donor verification, cold temporary test, actual mesh/material and physical contacts. Source inputs remain immutable. No captured images or new donor body."""
from pathlib import Path
import json,hashlib,os,shutil,subprocess,tempfile,time
P=Path(__file__).resolve().parents[1];s=json.loads((P/'author/source-pins.json').read_text());l=json.loads((P/'author/layout.json').read_text());local=json.loads(Path(os.environ['GLASS_LOCAL_MAP']).read_text());receiver=Path(os.environ['GLASS_RECEIVER']);root=Path(tempfile.mkdtemp(prefix='brackenpass-native-'));home=root/'home';home.mkdir();sha=lambda b:hashlib.sha256(b).hexdigest();checks=[]
(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Exact original glass source and physical sweep draft"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
def stage(a,dst,r):
 b=a.read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];p=root/dst;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);checks.append((str(dst),r))
for r in s['source_body_pins']:assert r['exact'];stage(Path(local[r['repository_destination']]),r['repository_destination'],r)
for r in s['receiver_pins']:stage(receiver/r['fixture'],r['fixture'].replace('threshold/','host/',1) if r['fixture'].startswith('threshold/')else r['fixture'].removeprefix('donors/'),r)
dest=root/l['candidate_scene_path'];dest.parent.mkdir(parents=True,exist_ok=True);b=(P/'production'/Path(l['candidate_scene_path']).name).read_bytes();assert sha(b)==l['actual_new_scene_sha256'];dest.write_bytes(b)
shutil.copyfile(P/'author/layout.json',root/'new-layout.json');shutil.copyfile(P/'author/verify.gd',root/'verify.gd')
out=root/'actual.json';env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',GLASS_NATIVE_RESULT=str(out))
start=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=300);cold=time.monotonic()-start;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);start=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--script','res://verify.gd'],env=env,capture_output=True,text=True,timeout=120);elapsed=time.monotonic()-start;print('native import',cold,'validation',elapsed,'exit',r.returncode,r.stdout[-4000:],r.stderr[-3000:],flush=True);assert out.exists()
d=json.loads(out.read_text());sidecars=[]
for dst,pin in checks:
 b=(root/dst).read_bytes()
 if dst.endswith('.import')and sha(b)!=pin['sha256']:
  orig=(root/dst.removesuffix('.import')).read_bytes();r0=next(rr for dd,rr in checks if dd==dst.removesuffix('.import'));assert sha(orig)==r0['sha256'] and ('source_file="res://'+dst.removesuffix('.import')+'"')in b.decode();sidecars.append({'path':dst,'original':pin['sha256'],'temporary_importer_generated':sha(b),'original_raw_body_exact':True})
 else:assert len(b)==pin['bytes']and sha(b)==pin['sha256']
d['source_cold_import_seconds']=cold;d['validation_seconds']=elapsed;d['original_verified_ordinary_source_paths']=len(s['source_body_pins']);d['original_receiver_paths']=len(s['receiver_pins']);d['fixture_only_generated_sidecars']=sidecars;d['actual_native_exit']=r.returncode;d['actual_native_stderr']=r.stderr
(P/'proof/actual-native-validation.json').write_text(json.dumps(d,indent=2)+'\n');print('native report',d['count'],len(d['failed']),str(root),flush=True)
