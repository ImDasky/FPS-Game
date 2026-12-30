"""Actual two sibling native cold scene tests with shared exact original Sella wood stock and actual exact original Linton native tabletop receiver, staged only in disposable fixture. Original source table body/materials not duplicated into deliverables."""
from pathlib import Path
import json,os,hashlib,shutil,tempfile,subprocess,time
P=Path(__file__).resolve().parents[1];assets=P.parents[2]/'assets';pins=json.load(open(P/'author/source-pins.json'));cfg=json.load(open(P/'proof/authored-two-storage-box-source.json'));wood=Path(os.environ['BOX_ORIGINAL_WOOD']);table=Path(os.environ['BOX_ORIGINAL_TABLE']);sha=lambda b:hashlib.sha256(b).hexdigest();roots=[assets/'02'/a['asset_id']/'r1-storage-native-draft'/'production'for a in cfg['assets']];rows=[]
def stage():
 host=Path(tempfile.mkdtemp(prefix='storage-box-native-'));home=host/'home';home.mkdir();(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Exact original table and two storage box native source candidates"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for r in pins['original_wood_source_paths']:
  b=(wood/r['runtime_path']).read_bytes();assert len(b)==r['size']and sha(b)==r['sha256'];q=host/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 for r in pins['original_table_receiver_runtime_paths']+pins['original_table_receiver_external_runtime_stock_paths']:
  b=(table/r['runtime_path']).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];q=host/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 for src in roots:
  for p in src.rglob('*'):
   if p.is_file():
    q=host/p.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
 shutil.copyfile(P/'proof/authored-two-storage-box-source.json',host/'boxes-cfg.json');shutil.copyfile(P/'author/verify.gd',host/'storage-boxes-verify.gd')
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',BOX_NATIVE_RESULT=str(host/'boxes-native-receipt.json'),BOX_NATIVE_ARRAYS=str(host/'boxes-native-arrays.json'))
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);dt=time.monotonic()-t
 assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return host,env,dt
obj=[(src,p)for src in roots for p in src.rglob('*.obj')];assert len(obj)==4
if any(not p.with_suffix('.obj.import').exists()for src,p in obj):
 host,env,dt=stage();rows.append({'scope':'First native metadata import staging only','actual_import_seconds':dt})
 for src,p in obj:
  f=(host/p.relative_to(src)).with_suffix('.obj.import');b=f.read_text();assert 'force_disable_mesh_compression='in b;p.with_suffix('.obj.import').write_text(b.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true'))
host,env,dt=stage();rows.append({'scope':'Fresh complete original source/native precision candidate import','actual_import_seconds':dt})
for src,p in obj:
 q=host/p.relative_to(src);assert sha(p.read_bytes())==sha(q.read_bytes()) and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text()
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://storage-boxes-verify.gd'],env=env,capture_output=True,text=True,timeout=120);elapsed=time.monotonic()-t;print('actual batch cold import',dt,'native validate',elapsed,'exit',r.returncode,r.stdout[-4000:],r.stderr[-3000:],flush=True)
out=host/'boxes-native-receipt.json';assert out.exists();d=json.loads(out.read_text());updates=[]
for x in pins['original_wood_source_paths']:
 b=(host/x['runtime_path']).read_bytes()
 if x['runtime_path'].endswith('.import')and sha(b)!=x['sha256']:
  raw=x['runtime_path'].removesuffix('.import');r0=next(r for r in pins['original_wood_source_paths']if r['runtime_path']==raw);assert sha((host/raw).read_bytes())==r0['sha256']and 'source_file="res://'+raw+'"'in b.decode();updates.append({'path':x['runtime_path'],'exact_original_sha':x['sha256'],'temporary_importer_metadata_sha':sha(b),'raw_original_exact':True})
 else:assert len(b)==x['size']and sha(b)==x['sha256']
for x in pins['original_table_receiver_runtime_paths']+pins['original_table_receiver_external_runtime_stock_paths']:
 b=(host/x['runtime_path']).read_bytes();assert len(b)==x['bytes']and sha(b)==x['sha256']
d['actual_source_import_runs']=rows;d['actual_native_validation_seconds']=elapsed;d['actual_native_exit']=r.returncode;d['actual_validation_stderr']=r.stderr;d['actual_original_wood_stock_pins']=len(pins['original_wood_source_paths']);d['actual_original_table_receiver_source_pins']=len(pins['original_table_receiver_runtime_paths'])+len(pins['original_table_receiver_external_runtime_stock_paths']);d['fixture_only_import_sidecar_updates']=updates;d['actual_native_array_export_sha256']=sha((host/'boxes-native-arrays.json').read_bytes());(P/'proof/actual-native-two-storage-boxes.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['BOX_NATIVE_TEMP_RESULT']).write_text(str(host)+'\n');print('native',d['actual_native_checks_total'],d['actual_native_checks_failed'],str(host),flush=True)
