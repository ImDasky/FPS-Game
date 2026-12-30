"""Fresh exact original stock and Rowan reference; source helper-generated crate overlay only. First import obtains native precision sidecars, second cold import honors explicit force_disable_mesh_compression from first load. No original stock published or copied into production."""
from pathlib import Path
import os,json,hashlib,shutil,tempfile,subprocess,time
P=Path(__file__).resolve().parents[1];s=json.load(open(P/'author/source-pins.json'));cfg=json.load(open(P/'proof/authored-source-geometry.json'));stock=Path(os.environ['CRATE_ORIGINAL_STOCK']);receiver=Path(os.environ['CRATE_ROWAN_RECEIVER']);source=P/'production';sha=lambda b:hashlib.sha256(b).hexdigest();runs=[]
def stage():
 host=Path(tempfile.mkdtemp(prefix='lyndmere-native-'));home=host/'home';home.mkdir();(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Lyndmere exact source and Rowan geometry native fixture"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for r in s['original_stock']:
  b=(stock/r['runtime_path']).read_bytes();assert len(b)==r['size']and sha(b)==r['sha256'];q=host/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 pin=next(x for x in s['original_rowan_receiver']['original_sources']if x['filename'].endswith('.res'));rpath=Path('assets/map001/architecture/A-FLOOR-001')/pin['filename'];b=(receiver/rpath).read_bytes();assert len(b)==pin['bytes']and sha(b)==pin['sha256'];dest=host/rpath;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 # Same existing exact original Rowan diagnostic fixture, from retained original tested source.
 rf=receiver/'PF_ExactRowanReceiver.tscn';rb=rf.read_bytes();assert len(rb)==s['original_local_native_receiver_fixture']['bytes']and sha(rb)==s['original_local_native_receiver_fixture']['sha256'];shutil.copyfile(rf,host/rf.name);assert 'size = Vector3(2, 0.15, 2)'in rf.read_text()and 'position = Vector3(1, -0.075, 1)'in rf.read_text()
 for p in source.rglob('*'):
  if p.is_file():
   q=host/p.relative_to(source);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
 shutil.copyfile(P/'proof/authored-source-geometry.json',host/'crate-native-cfg.json');shutil.copyfile(P/'author/verify.gd',host/'verify_crate.gd')
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',CRATE_NATIVE_RESULT=str(host/'native-receipt.json'),CRATE_NATIVE_ARRAYS=str(host/'actual-native-arrays.json'))
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);dt=time.monotonic()-t;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return host,env,dt
paths=list(source.rglob('*.obj'));assert len(paths)==2
if any(not p.with_suffix('.obj.import').exists() for p in paths):
 host,env,dt=stage();runs.append({'scope':'First ordinary importer metadata staging only; no quality or render claim','import_seconds':dt})
 for p in paths:
  q=(host/p.relative_to(source)).with_suffix('.obj.import');s0=q.read_text();assert 'force_disable_mesh_compression='in s0;p.with_suffix('.obj.import').write_text(s0.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true'))
host,env,dt=stage();runs.append({'scope':'Independent source-precise cold importer with explicitly disabled compression from first load','import_seconds':dt})
for p in paths:
 q=host/p.relative_to(source);assert sha(q.read_bytes())==sha(p.read_bytes())and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text()
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://verify_crate.gd'],env=env,capture_output=True,text=True,timeout=120);elapsed=time.monotonic()-t;print('actual cold import',dt,'native validation',elapsed,'exit',r.returncode,r.stdout[-4000:],r.stderr[-3000:],flush=True);out=host/'native-receipt.json';assert out.exists();d=json.loads(out.read_text())
updates=[]
for x in s['original_stock']:
 b=(host/x['runtime_path']).read_bytes()
 if x['runtime_path'].endswith('.import')and sha(b)!=x['sha256']:
  raw=x['runtime_path'].removesuffix('.import');o=next(q for q in s['original_stock']if q['runtime_path']==raw);assert sha((host/raw).read_bytes())==o['sha256']and ('source_file="res://'+raw+'"')in b.decode();updates.append({'path':x['runtime_path'],'original_sha':x['sha256'],'local_importer_generated_sha':sha(b),'raw_original_exact':True})
 else:assert len(b)==x['size']and sha(b)==x['sha256']
d['actual_source_import_runs']=runs;d['actual_native_validation_seconds']=elapsed;d['actual_native_exit']=r.returncode;d['actual_native_stderr']=r.stderr;d['actual_exact_original_stock_paths']=len(s['original_stock']);d['fixture_generated_import_sidecar_updates']=updates;d['actual_native_array_export_sha256']=sha((host/'actual-native-arrays.json').read_bytes());(P/'proof/actual-native-validation.json').write_text(json.dumps(d,indent=2)+'\n')
Path(os.environ['CRATE_NATIVE_TEMP_RESULT']).write_text(str(host)+'\n');print('native actual',d['count'],len(d['failed']),'host',host,flush=True)
