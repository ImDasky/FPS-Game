"""Exact same native donor/receiver test fixture that was independently imported previously. Stage only the new source candidate; imported source body guard, no stock copies into production."""
from pathlib import Path
import os,json,hashlib,shutil,subprocess,time
P=Path(__file__).resolve().parents[1];pins=json.loads((P/'author/source-pins.json').read_text());root=Path(os.environ['SPALL_NATIVE_HOST']);home=root/'home';code=P/'production';sha=lambda b:hashlib.sha256(b).hexdigest();paths={}
for r in pins['material_source']:paths[r['repo_path']]=r
for r in pins['receiver_pins']:paths[r['fixture'].replace('threshold/','host/',1)if r['fixture'].startswith('threshold/')else r['fixture'].removeprefix('donors/')]=r
def guard():
 for k,r in paths.items():
  b=(root/k).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256']
guard();dest=root/'work/map001/assets/04/F-CONCRETE-008/r1-family-draft/production';dest.mkdir(parents=True,exist_ok=True)
for f in code.rglob('*'):
 if f.is_file():
  q=dest/f.relative_to(code);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(f.read_bytes())
shutil.copyfile(P/'proof/authored-geometry.json',root/'halecliff-source-proof.json');shutil.copyfile(P/'author/verify.gd',root/'halecliff-verify.gd');out=root/'halecliff-native-result.json';env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',SPALL_NATIVE_RESULT=str(out))
start=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=180);imp=time.monotonic()-start;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);start=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--script','res://halecliff-verify.gd'],env=env,capture_output=True,text=True,timeout=120);elapsed=time.monotonic()-start;print('actual incremental source import',imp,'native validation',elapsed,'exit',r.returncode,r.stdout[-3000:],r.stderr[-3000:],flush=True);assert out.exists();guard();d=json.loads(out.read_text());d['actual_incremental_source_import_seconds']=imp;d['actual_native_validation_seconds']=elapsed;d['actual_native_exit']=r.returncode;d['actual_native_stderr']=r.stderr;d['actual_reused_source_runtime_paths']=len(pins['material_source']);d['actual_original_receiver_paths']=len(pins['receiver_pins']);(P/'proof/actual-native-validation.json').write_text(json.dumps(d,indent=2)+'\n');print('actual report',d['count'],len(d['failed']),flush=True)
