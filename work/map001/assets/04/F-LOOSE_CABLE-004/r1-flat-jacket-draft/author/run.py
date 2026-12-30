"""Original exact native polymer donor and known physical receiver fixture; actual new source PackedScene and all real material bindings tested. No render, optics, new donor, or other asset writes."""
from pathlib import Path
import json,hashlib,os,shutil,subprocess,time
P=Path(__file__).resolve().parents[1];s=json.load(open(P/'author/source-pins.json'));root=Path(os.environ['MEREWICK_NATIVE_HOST']);home=root/'home';sha=lambda b:hashlib.sha256(b).hexdigest()
def guard():
 updates=[]
 for r in s['donor_pins']:
  q=root/r['path'];b=q.read_bytes()
  if r['path'].endswith('.import') and (sha(b)!=r['sha256']or len(b)!=r['bytes']):
   orig=r['path'].removesuffix('.import');r0=next(x for x in s['donor_pins']if x['path']==orig);assert sha((root/orig).read_bytes())==r0['sha256'] and ('source_file="res://'+orig+'"')in b.decode();updates.append({'path':r['path'],'original_exact_sha':r['sha256'],'temporary_import_generated_sha':sha(b),'original_raw_body_exact':True})
  else:assert sha(b)==r['sha256']and len(b)==r['bytes']
 for r in s['receiver_pins']:
  dst=r['fixture'].replace('threshold/','host/',1)if r['fixture'].startswith('threshold/')else r['fixture'].removeprefix('donors/');b=(root/dst).read_bytes();assert sha(b)==r['sha256']and len(b)==r['bytes']
 return updates
before=guard();src=P/'production';dest=root/'work/map001/assets/04/F-LOOSE_CABLE-004/r1-flat-jacket-draft/production';files=[]
for p in src.rglob('*'):
 if p.is_file():
  q=dest/p.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
  if p.suffix=='.obj':files.append((p,q))
shutil.copyfile(P/'proof/authored-source-geometry.json',root/'merewick-authored-source.json');shutil.copyfile(P/'author/verify.gd',root/'merewick-verify.gd');out=root/'merewick-native-result.json';env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',MEREWICK_NATIVE_RESULT=str(out))
def imp():
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=180);assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return time.monotonic()-t
dt=imp();changed=False
for p,q in files:
 i=q.with_suffix('.obj.import');ss=i.read_text();assert 'force_disable_mesh_compression='in ss
 if 'force_disable_mesh_compression=false'in ss:changed=True;ss=ss.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true');i.write_text(ss)
 p.with_suffix('.obj.import').write_text(ss)
dt2=imp()if changed else 0.
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--script','res://merewick-verify.gd'],env=env,capture_output=True,text=True,timeout=120);elapsed=time.monotonic()-t;print('actual original source import',dt,'precision reimport',dt2,'native scene test',elapsed,'exit',r.returncode,r.stdout[-4000:],r.stderr[-3000:],flush=True);assert out.exists();after=guard()
d=json.loads(out.read_text());d['actual_source_import_seconds']=dt;d['actual_precision_reimport_seconds']=dt2;d['actual_native_validation_seconds']=elapsed;d['actual_native_exit']=r.returncode;d['actual_native_stderr']=r.stderr;d['actual_source_stock_runtime_and_sidecar_paths']=len(s['donor_pins']);d['actual_receiver_source_paths']=len(s['receiver_pins']);d['fixture_only_generated_import_sidecars_before']=before;d['fixture_only_generated_import_sidecars_after']=after;(P/'proof/actual-native-validation.json').write_text(json.dumps(d,indent=2)+'\n');print(d['count'],len(d['failed']),flush=True)
