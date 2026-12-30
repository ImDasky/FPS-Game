"""Actual native precise meshes and matched physically undisplaced source control, exact retained original hardscape + PBR stock. No original stock duplication in project."""
from pathlib import Path
import os,json,hashlib,tempfile,subprocess,shutil,time
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';pins=json.load(open(D/'author/source-pins.json'));cfg=D/'proof/authored-three-distinct-marker-source.json';cc=json.load(open(cfg));sha=lambda b:hashlib.sha256(b).hexdigest();roots=[assets/'02'/q['asset_id']/'r1-native-draft'/'production'for q in cc['assets']];control=Path(os.environ['MARKER_CONTROL_ROOT']);assert control.is_dir()
def stage():
 host=Path(tempfile.mkdtemp(prefix='civic-marker-cold-'));home=host/'home';home.mkdir();(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Three original decorative static civic markers and exact native hardscape"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 local=json.loads(Path(os.environ['MARKER_ORIGINAL_RUNTIME_LOCAL_MAP']).read_text())if os.environ.get('MARKER_ORIGINAL_RUNTIME_LOCAL_MAP')else {}
 for r in pins['original_native_runtime_pins']:
  b=Path(local.get(r['native_project_path'],r['source_path'])).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];q=host/r['native_project_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 for src in roots:
  for p in src.rglob('*'):
   if p.is_file():q=host/p.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
 for p in control.glob('*.obj*'):
  q=host/'controls'/p.name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
 shutil.copyfile(cfg,host/'markers-cfg.json');shutil.copyfile(D/'author/verify.gd',host/'markers-verify.gd')
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',MARKER_NATIVE_REPORT=str(host/'native-report.json'),MARKER_NATIVE_ARRAYS=str(host/'native-arrays.json'))
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);dt=time.monotonic()-t;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:]);return host,env,dt
objs=[(src,p)for src in roots for p in src.rglob('*.obj')];controls=[(control,p)for p in control.glob('*.obj')];assert len(objs)==len(controls)==6;rows=[]
def dest(host,src,p):return host/'controls'/p.name if src==control else host/p.relative_to(src)
if any(not p.with_suffix('.obj.import').exists()for src,p in objs+controls):
 host,env,dt=stage();rows.append({'scope':'Initial actual metadata source/control cold only','seconds':dt})
 for src,p in objs+controls:
  q=dest(host,src,p).with_suffix('.obj.import');b=q.read_text();assert 'force_disable_mesh_compression='in b;p.with_suffix('.obj.import').write_text(b.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('generate_lods=true','generate_lods=false'))
host,env,dt=stage();rows.append({'scope':'Fresh full native exact authored candidate/control mesh precision and LOD','seconds':dt})
for src,p in objs+controls:
 q=dest(host,src,p);assert sha(q.read_bytes())==sha(p.read_bytes())and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text()and 'generate_lods=false'in q.with_suffix('.obj.import').read_text()
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://markers-verify.gd'],env=env,capture_output=True,text=True,timeout=180);sec=time.monotonic()-t;print('actual native',dt,sec,r.returncode,r.stdout[-4000:],r.stderr[-3000:],flush=True);out=host/'native-report.json';assert out.exists();d=json.load(open(out))
for x in pins['original_native_runtime_pins']:assert sha((host/x['native_project_path']).read_bytes())==x['sha256']
d.update({'actual_native_arrays_sha256':sha((host/'native-arrays.json').read_bytes()),'actual_cold_import_runs':rows,'actual_native_seconds':sec,'actual_native_exit':r.returncode,'actual_stderr':r.stderr,'exact_original_native_body_count':len(pins['original_native_runtime_pins'])})
(D/'proof/actual-native-marker-validation.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['MARKER_NATIVE_TEMP_RESULT']).write_text(str(host)+'\n');print('actual',d['checks_total'],d['checks_failed'],host)
