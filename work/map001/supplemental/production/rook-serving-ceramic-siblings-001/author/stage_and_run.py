"""Actual fresh native shared original Rook material + whole original Linton tabletop scene; only new candidate OBJ precision metadata. No donor duplication or original sidecar candidate changes."""
from pathlib import Path
import os,json,hashlib,tempfile,shutil,subprocess,time
D=Path(__file__).resolve().parents[1];assets=D.parents[2]/'assets';pins=json.load(open(D/'author/source-pins.json'));cfg=D/'proof/authored-two-distinct-ceramic-source.json';cc=json.load(open(cfg));sha=lambda b:hashlib.sha256(b).hexdigest();roots=[assets/'02'/q['asset_id']/'r1-native-source-draft'/'production' for q in cc['assets']]
def stage():
 h=Path(tempfile.mkdtemp(prefix='rook-ceramic-siblings-native-'));home=h/'home';home.mkdir()
 (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Exact original Rook and Linton native servingware siblings"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for r in pins['original_source_rows']:
  raw=(Path(os.environ['CERAMIC_ORIGINAL_'+r['staging_role'].upper()])/r['runtime_path']).read_bytes();assert len(raw)==r['bytes']and sha(raw)==r['sha256'];q=h/r['runtime_path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
 current=pins['current_original_normal_sidecar'];b=current['body'].encode();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==current['git_blob'];(h/current['runtime_path']).write_bytes(b)
 for src in roots:
  for f in src.rglob('*'):
   if f.is_file():q=h/f.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(f.read_bytes())
 shutil.copyfile(cfg,h/'ceramics-cfg.json');shutil.copyfile(D/'author/verify.gd',h/'ceramics-verify.gd')
 e=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',CERAMIC_NATIVE_REPORT=str(h/'native-report.json'),CERAMIC_NATIVE_ARRAYS=str(h/'native-arrays.json'))
 t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(h),'--editor','--import','--quit'],env=e,capture_output=True,text=True,timeout=180);d=time.monotonic()-t;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-3000:]);return h,e,d
obj=[(src,p)for src in roots for p in src.rglob('*.obj')];assert len(obj)==6;rows=[]
if any(not p.with_suffix('.obj.import').exists()for src,p in obj):
 h,e,t=stage();rows.append({'scope':'First actual native metadata cold import only','seconds':t})
 for src,p in obj:
  f=(h/p.relative_to(src)).with_suffix('.obj.import');b=f.read_text();assert 'force_disable_mesh_compression='in b;p.with_suffix('.obj.import').write_text(b.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('generate_lods=true','generate_lods=false'))
h,e,t=stage();rows.append({'scope':'Fresh precise native actual authored LOD import','seconds':t})
for src,p in obj:
 f=h/p.relative_to(src);assert sha(f.read_bytes())==sha(p.read_bytes())and 'force_disable_mesh_compression=true'in f.with_suffix('.obj.import').read_text()and 'generate_lods=false'in f.with_suffix('.obj.import').read_text()
t0=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(h),'--script','res://ceramics-verify.gd'],env=e,capture_output=True,text=True,timeout=120);sec=time.monotonic()-t0;print('native',t,sec,r.returncode,r.stdout[-3500:],r.stderr[-3000:],flush=True);p=h/'native-report.json';assert p.exists();d=json.load(open(p))
for x in pins['original_source_rows']:
 if x['runtime_path'].endswith('.import'):continue
 b=(h/x['runtime_path']).read_bytes();assert len(b)==x['bytes']and sha(b)==x['sha256']
current=pins['current_original_normal_sidecar'];assert (h/current['runtime_path']).read_bytes()==current['body'].encode()
d.update({'native_arrays_sha256':sha((h/'native-arrays.json').read_bytes()),'actual_cold_import_runs':rows,'actual_native_seconds':sec,'actual_native_exit':r.returncode,'actual_stderr':r.stderr,'actual_original_stock_count':len(pins['original_source_rows'])})
(D/'proof/actual-native-ceramic-validation.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['CERAMIC_NATIVE_TEMP_RESULT']).write_text(str(h)+'\n');print('actual',d['checks_total'],d['checks_failed'],h)
