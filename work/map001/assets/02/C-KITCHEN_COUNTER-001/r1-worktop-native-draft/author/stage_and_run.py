"""Cold native exact retained stock test; disposable staged source, no stock duplication in asset."""
from pathlib import Path
import os,json,hashlib,tempfile,shutil,subprocess,time
P=Path(__file__).resolve().parents[1];pins=json.load(open(P/'author/source-pins.json'));cfg=P/'proof/authored-worktop-source.json';sha=lambda b:hashlib.sha256(b).hexdigest()
def stage():
 host=Path(tempfile.mkdtemp(prefix='ashwick-native-'));home=host/'home';home.mkdir()
 (host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Ashwick static original worktop and exact Harecroft original native floor"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for r in pins['original_source_rows']:
  raw=(Path(os.environ["COUNTER_ORIGINAL_"+r['staging_role'].upper()])/r['runtime_path']).read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256'];q=host/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
 for f in (P/'production').rglob('*'):
  if f.is_file():q=host/f.relative_to(P/'production');q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(f.read_bytes())
 shutil.copyfile(cfg,host/'counter-cfg.json');shutil.copyfile(P/'author/verify.gd',host/'counter-verify.gd')
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',COUNTER_REPORT=str(host/'native-report.json'),COUNTER_ARRAYS=str(host/'native-arrays.json'))
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);dt=time.monotonic()-t
 assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return host,env,dt
obj=list((P/'production').rglob('*.obj'));assert len(obj)==4;rows=[]
if any(not p.with_suffix('.obj.import').exists()for p in obj):
 host,env,dt=stage();rows.append({'scope':'Cold source importer sidecar generation only','seconds':dt})
 for p in obj:
  f=(host/p.relative_to(P/'production')).with_suffix('.obj.import');b=f.read_text();assert 'force_disable_mesh_compression='in b;p.with_suffix('.obj.import').write_text(b.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('generate_lods=true','generate_lods=false'))
host,env,dt=stage();rows.append({'scope':'Fresh cold actual native import exact source precision','seconds':dt})
for p in obj:
 q=host/p.relative_to(P/'production');assert sha(p.read_bytes())==sha(q.read_bytes()) and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text() and 'generate_lods=false'in q.with_suffix('.obj.import').read_text()
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://counter-verify.gd'],env=env,capture_output=True,text=True,timeout=120);seconds=time.monotonic()-t
print('actual cold',dt,'native validation',seconds,'exit',r.returncode,r.stdout[-4000:],r.stderr[-4000:]);out=host/'native-report.json';assert out.exists();d=json.loads(out.read_bytes());metadata=[]
for x in pins['original_source_rows']:
 q=host/x['runtime_path'];b=q.read_bytes()
 if q.name.endswith('.import') and sha(b)!=x['sha256']:
  raw=q.relative_to(host).as_posix().removesuffix('.import');r0=next(r for r in pins['original_source_rows']if r['runtime_path']==raw);assert sha((host/raw).read_bytes())==r0['sha256'] and 'source_file="res://'+raw+'"'in b.decode();metadata.append({'runtime_path':x['runtime_path'],'original_sha':x['sha256'],'fixture_importer_sha':sha(b),'exact_original_source':True})
 else:assert len(b)==x['bytes'] and sha(b)==x['sha256']
d.update({'actual_cold_import_runs':rows,'native_validation_seconds':seconds,'native_exit':r.returncode,'stderr':r.stderr,'exact_original_source_count':len(pins['original_source_rows']),'fixture_only_metadata_updates':metadata,'native_arrays_sha256':sha((host/'native-arrays.json').read_bytes())})
(P/'proof/actual-native-counter-validation.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['COUNTER_NATIVE_TEMP_RESULT']).write_text(str(host)+'\n');print('native exact',d['checks_total'],d['checks_failed'],host)
