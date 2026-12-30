"""Actual complete native receiver and own source cold tests; existing exact original stock staged ephemeral only."""
import json,os,shutil
from pathlib import Path
from stage_base import stage,cold,run,sha,D,pins
assets=D.parents[2]/'assets';cfg=D/'proof/authored-two-distinct-sign-source.json';cc=json.load(open(cfg));roots=[assets/'02'/q['asset_id']/'r1-native-draft'/'production'for q in cc['assets']]
def stage0():
 h,e=stage('merchant-sign-native',roots);shutil.copyfile(cfg,h/'sign-cfg.json');shutil.copyfile(D/'author/verify.gd',h/'sign-verify.gd');e.update({'SIGN_NATIVE_REPORT':str(h/'native-report.json'),'SIGN_NATIVE_ARRAYS':str(h/'native-arrays.json')});return h,e,cold(h,e)
obj=[(root,p)for root in roots for p in root.rglob('*.obj')];assert len(obj)==4;rows=[]
if any(not p.with_suffix('.obj.import').exists()for src,p in obj):
 h,e,t=stage0();rows.append({'scope':'Initial actual source precision metadata generation only','seconds':t})
 for src,p in obj:
  i=(h/p.relative_to(src)).with_suffix('.obj.import');b=i.read_text();assert 'force_disable_mesh_compression='in b;p.with_suffix('.obj.import').write_text(b.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('generate_lods=true','generate_lods=false'))
h,e,t=stage0();rows.append({'scope':'Fresh precise authored LOD source native cold import','seconds':t})
for src,p in obj:
 q=h/p.relative_to(src);assert sha(q.read_bytes())==sha(p.read_bytes())and 'force_disable_mesh_compression=true'in q.with_suffix('.obj.import').read_text()and 'generate_lods=false'in q.with_suffix('.obj.import').read_text()
r,sec=run(h,e,'sign-verify.gd');p=h/'native-report.json';assert p.exists();d=json.load(open(p))
for r0 in pins['original_runtime_source_rows']:
 if not r0['runtime_path'].endswith('.import'):assert sha((h/r0['runtime_path']).read_bytes())==r0['sha256']
d.update({'actual_cold_import_runs':rows,'actual_native_seconds':sec,'actual_native_exit':r.returncode,'actual_stderr':r.stderr,'native_arrays_sha256':sha((h/'native-arrays.json').read_bytes()),'exact_original_source_rows':len(pins['original_runtime_source_rows'])})
(D/'proof/actual-native-merchant-sign-validation.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['SIGN_NATIVE_TEMP_RESULT']).write_text(str(h)+'\n');print('actual native result',d['checks_total'],d['checks_failed'],h)
