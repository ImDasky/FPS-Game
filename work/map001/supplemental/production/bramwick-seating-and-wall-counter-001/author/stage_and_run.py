"""Original full native source candidates; original canonical source stock and receiver. Actual cold source verification, candidate-only own sidecar precision."""
from pathlib import Path
import json,os,hashlib,shutil
from stage_base import make_host,cold,run,sha,D,pins
assets=D.parents[2]/'assets';cfg=D/'proof/authored-two-distinct-source.json';cc=json.load(open(cfg));roots=[assets/'02'/q['asset_id']/'r1-native-draft'/'production'for q in cc['assets']]
def stage():
 h,env=make_host('bramwick-native-furniture',roots);shutil.copyfile(cfg,h/'furniture-cfg.json');shutil.copyfile(D/'author/verify.gd',h/'furniture-verify.gd');env.update({'COUNTER_REPORT':str(h/'native-result.json'),'COUNTER_ARRAYS':str(h/'native-arrays.json')})
 return h,env,cold(h,env)
obj=[(src,p)for src in roots for p in src.rglob('*.obj')];assert len(obj)==6;rows=[]
if any(not p.with_suffix('.obj.import').exists()for src,p in obj):
 h,e,t=stage();rows.append({'scope':'First cold source metadata only','seconds':t})
 for src,p in obj:
  f=(h/p.relative_to(src)).with_suffix('.obj.import');b=f.read_text();assert 'force_disable_mesh_compression='in b;p.with_suffix('.obj.import').write_text(b.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('generate_lods=true','generate_lods=false'))
h,e,t=stage();rows.append({'scope':'Independent fresh cold precise source authored LOD','seconds':t})
for src,p in obj:
 q=h/p.relative_to(src);assert sha(p.read_bytes())==sha(q.read_bytes()) and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text() and 'generate_lods=false'in q.with_suffix('.obj.import').read_text()
r,sec=run(h,e,'furniture-verify.gd');out=h/'native-result.json';assert out.exists();d=json.load(open(out))
for x in pins['original_source_rows']+pins['wall_native_source_rows']:
 if x['runtime_path'].endswith('.import'):continue
 f=h/x['runtime_path'];assert sha(f.read_bytes())==x['sha256'],(x['runtime_path'],'source body changed')
cur=pins['current_canonical_normal_sidecar'];assert (h/cur['runtime_path']).read_bytes()==cur['body'].encode()
d.update({'native_arrays_sha256':sha((h/'native-arrays.json').read_bytes()),'actual_cold_import_runs':rows,'actual_native_seconds':sec,'actual_native_exit':r.returncode,'actual_stderr':r.stderr,'original_raw_source_count':sum(not x['runtime_path'].endswith('.import')for x in pins['original_source_rows']+pins['wall_native_source_rows']),'current_original_Elsen_sidecar_exact':True})
(D/'proof/actual-native-furniture-validation.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['COUNTER_NATIVE_TEMP_RESULT']).write_text(str(h)+'\n');print('native',d['checks_total'],d['checks_failed'],h)
