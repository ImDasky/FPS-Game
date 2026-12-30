"""Actual shared cold family test, exact original native materials, original current Elsen sidecar and original native Harecroft. No mip candidate overlay."""
from pathlib import Path
import os,json,hashlib,tempfile,shutil,subprocess,time
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';pins=json.load(open(D/'author/source-pins.json'));cfg=D/'proof/authored-two-source-siblings.json';cc=json.load(open(cfg));sha=lambda b:hashlib.sha256(b).hexdigest();roots=[assets/'02'/q['asset_id']/'r1-counter-native-draft'/'production' for q in cc['assets']]
def stage():
 host=Path(tempfile.mkdtemp(prefix='counter-family-native-'));home=host/'home';home.mkdir()
 (host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Actual original native countertop sibling family with Harecroft"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for r in pins['original_source_rows']:
  raw=(Path(os.environ["COUNTER_ORIGINAL_"+r['staging_role'].upper()])/r['runtime_path']).read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256'];q=host/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
 cur=pins['current_canonical_normal_sidecar'];raw=cur['body'].encode();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==cur['git_blob'];(host/cur['runtime_path']).write_bytes(raw)
 for p in (host/'Map001/Props/C-TABLE-006/textures').glob('*.png.import'):raise ValueError(('Unexpected original canonical missing sidecar',p))
 for src in roots:
  for f in src.rglob('*'):
   if f.is_file():q=host/f.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(f.read_bytes())
 fixture=json.loads(cfg.read_text());sel_path=D/'author/selected-native-receiver-placement.json'
 if sel_path.exists():
  sel=json.load(open(sel_path));q=next(a for a in fixture['assets']if a['asset_id']==sel['asset_id']);assert q['receiver_position']==sel['original_position_xz_m'];q['receiver_position']=sel['selected_fixture_position_xz_m']
 (host/'counter-family-cfg.json').write_text(json.dumps(fixture));shutil.copyfile(D/'author/verify.gd',host/'counter-family-verify.gd')
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',COUNTER_REPORT=str(host/'native-report.json'),COUNTER_ARRAYS=str(host/'native-arrays.json'))
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);dt=time.monotonic()-t
 assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return host,env,dt
obj=[(src,p)for src in roots for p in src.rglob('*.obj')];assert len(obj)==8;rows=[]
if any(not p.with_suffix('.obj.import').exists()for src,p in obj):
 host,env,dt=stage();rows.append({'scope':'First family cold source importer metadata generation only','seconds':dt})
 for src,p in obj:
  f=(host/p.relative_to(src)).with_suffix('.obj.import');b=f.read_text();assert 'force_disable_mesh_compression='in b;p.with_suffix('.obj.import').write_text(b.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('generate_lods=true','generate_lods=false'))
host,env,dt=stage();rows.append({'scope':'Fresh cold family exact authored-LOD-only source geometry','seconds':dt})
for src,p in obj:
 q=host/p.relative_to(src);assert sha(p.read_bytes())==sha(q.read_bytes()) and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text() and 'generate_lods=false'in q.with_suffix('.obj.import').read_text()
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://counter-family-verify.gd'],env=env,capture_output=True,text=True,timeout=120);seconds=time.monotonic()-t;print('actual cold',dt,'native validation',seconds,'exit',r.returncode,r.stdout[-4000:],r.stderr[-4000:]);out=host/'native-report.json';assert out.exists();d=json.loads(out.read_bytes());metadata=[]
for x in pins['original_source_rows']:
 q=host/x['runtime_path'];b=q.read_bytes()
 if q.name.endswith('.import')and sha(b)!=x['sha256']:
  raw=q.relative_to(host).as_posix().removesuffix('.import');r0=next(r for r in pins['original_source_rows']if r['runtime_path']==raw);assert sha((host/raw).read_bytes())==r0['sha256'] and 'source_file="res://'+raw+'"'in b.decode();metadata.append({'runtime_path':x['runtime_path'],'original_sha':x['sha256'],'fixture_importer_sha':sha(b),'exact_original_source':True})
 else:assert len(b)==x['bytes'] and sha(b)==x['sha256']
cur=pins['current_canonical_normal_sidecar'];assert (host/cur['runtime_path']).read_bytes()==cur['body'].encode()
d.update({'actual_cold_import_runs':rows,'native_validation_seconds':seconds,'native_exit':r.returncode,'stderr':r.stderr,'exact_original_source_count':len(pins['original_source_rows']),'original_current_Elsen_normal_sidecar_exact':True,'fixture_only_metadata_updates':metadata,'native_arrays_sha256':sha((host/'native-arrays.json').read_bytes()),'fixture_only_receiver_override':json.load(open(D/'author/selected-native-receiver-placement.json')) if (D/'author/selected-native-receiver-placement.json').exists()else None})
(D/'proof/actual-native-counter-family-validation.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['COUNTER_NATIVE_TEMP_RESULT']).write_text(str(host)+'\n');print('native exact',d['checks_total'],d['checks_failed'],host)
