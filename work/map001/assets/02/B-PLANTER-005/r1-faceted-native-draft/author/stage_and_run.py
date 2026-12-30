"""Actual precise native candidate source plus matched no-height control meshes in ephemeral fixture, exact original native hardscape/Concrete040 bodies. No control mesh exported to production, no copied original donor."""
from pathlib import Path
import json,hashlib,os,tempfile,subprocess,shutil,time
P=Path(__file__).resolve().parents[1];s=json.load(open(P/'author/source-pins.json'));cfg=json.load(open(P/'proof/authored-geometry.json'));sha=lambda b:hashlib.sha256(b).hexdigest();source=P/'production';scratch=Path(tempfile.mkdtemp(prefix='stonemere-control-'));env0=dict(os.environ,PLANTER_CONTROL_OUTPUT=str(scratch));before={x['mesh_file']:x['mesh_sha256']for x in cfg['tiers'].values()}
r=subprocess.run(['python3',str(P/'author/build.py')],env=env0,capture_output=True,text=True,timeout=180);assert r.returncode==0,(r.stdout,r.stderr);cfg=json.load(open(P/'proof/authored-geometry.json'));assert before=={x['mesh_file']:x['mesh_sha256']for x in cfg['tiers'].values()}
control=json.load(open(scratch/'authored-control-proof.json'));(P/'proof/actual-control-source-hashes.json').write_text(json.dumps(control,indent=2)+'\n');rows=[]
def stage():
 host=Path(tempfile.mkdtemp(prefix='stonemere-native-'));home=host/'home';home.mkdir();(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Original exact concrete and paved receiver / hollow planter native source"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 local=json.loads(Path(os.environ['PLANTER_ORIGINAL_RUNTIME_LOCAL_MAP']).read_text()) if os.environ.get('PLANTER_ORIGINAL_RUNTIME_LOCAL_MAP') else {}
 for r in s['original_hardscape_runtime_paths']:
  b=Path(local.get(r['native_project_path'],r['source_path'])).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];q=host/r['native_project_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 for p in source.rglob('*'):
  if p.is_file():
   q=host/p.relative_to(source);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
 for p in scratch.glob('*.obj*'):
  q=host/'controls'/p.name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
 shutil.copyfile(P/'proof/authored-geometry.json',host/'planter-source-cfg.json');shutil.copyfile(P/'author/verify.gd',host/'verify-stonemere.gd')
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',PLANTER_NATIVE_RESULT=str(host/'actual-native-result.json'),PLANTER_NATIVE_ARRAYS=str(host/'actual-native-arrays.json'))
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);dt=time.monotonic()-t;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return host,env,dt
prod=list(source.rglob('*.obj'));con=list(scratch.glob('*.obj'));assert len(prod)==2 and len(con)==2
# Native importer precision metadata from actual first fixture. Cold new complete import honors source precise flags from first load.
host,env0,dt=stage();rows.append({'scope':'Initial actual metadata source/control import staging only','seconds':dt})
for p in prod+con:
 q=(host/p.relative_to(source))if p in prod else (host/'controls'/p.name);i=q.with_suffix('.obj.import');ss=i.read_text();assert 'force_disable_mesh_compression='in ss;p.with_suffix('.obj.import').write_text(ss.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true'))
host,env,dt=stage();rows.append({'scope':'Fresh native candidate and zero-height control exact source precision import','seconds':dt})
for p in prod+con:
 q=(host/p.relative_to(source))if p in prod else (host/'controls'/p.name)
 assert sha(p.read_bytes())==sha(q.read_bytes())and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text()
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://verify-stonemere.gd'],env=env,capture_output=True,text=True,timeout=120);elapsed=time.monotonic()-t;print('actual cold import',dt,'native verify',elapsed,'exit',r.returncode,r.stdout[-4000:],r.stderr[-3000:],flush=True);out=host/'actual-native-result.json';assert out.exists()
for x in s['original_hardscape_runtime_paths']:assert sha((host/x['native_project_path']).read_bytes())==x['sha256']
d=json.loads(out.read_text());d['actual_source_import_runs']=rows;d['actual_native_validation_seconds']=elapsed;d['actual_native_exit']=r.returncode;d['native_stderr']=r.stderr;d['actual_original_local_receiver_and_material_source_count']=len(s['original_hardscape_runtime_paths']);d['actual_native_array_export_sha256']=sha((host/'actual-native-arrays.json').read_bytes());(P/'proof/actual-native-planter-validation.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['PLANTER_NATIVE_TEMP_RESULT']).write_text(json.dumps({'host':str(host),'control_source':str(scratch)})+'\n');print(d['count'],len(d['failed']),flush=True)
