"""One exact original native receiver and natural donor source stage, no source copies into deliverable. Existing retained original GLBs remain private raw archive-backed; no Git LFS claim. Use same known physical hardscape, not soil."""
from pathlib import Path
import json,hashlib,tempfile,os,subprocess,time,shutil
P=Path(__file__).resolve().parents[1];s=json.load(open(P/'source/source-pins.json'));root=Path(tempfile.mkdtemp(prefix='thornmead-native-'));home=root/'home';home.mkdir();sha=lambda b:hashlib.sha256(b).hexdigest()
(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Exact original hardscape and Thornmead source draft"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
def stage(src,dst,r):
 b=Path(src).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];q=root/dst;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
local=json.loads(Path(os.environ['THORNMEAD_SOURCE_LOCAL_MAP']).read_text()) if os.environ.get('THORNMEAD_SOURCE_LOCAL_MAP') else {}
for r in s['original_native_runtime_pins']:stage(local.get(r['native_project_path'],r['source_path']),r['native_project_path'],r)
g=s['existing_source_grid'];stage(os.environ.get('THORNMEAD_GRID_LOCAL_PATH',g['original_source_local_path']),g['native_project_path'],g)
target=root/'civic-natural-rock-drafts';shutil.copyfile(P/'source/rounded_cobble_cluster.gd',target/'rounded_cobble_cluster.gd');shutil.copyfile(P/'native/PF_URB_ThornmeadRoundedCobbleCluster.tscn',target/'PF_URB_ThornmeadRoundedCobbleCluster.tscn');shutil.copyfile(P/'tests/verify_native_cluster.gd',root/'verify_thornmead.gd')
out=root/'thornmead-result.json';env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',THORNMEAD_NATIVE_RESULT=str(out))
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);imp=time.monotonic()-t
assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,r.stderr[-4000:])
t=time.monotonic();r=subprocess.run(['godot','--headless','--path',str(root),'--script','res://verify_thornmead.gd'],env=env,capture_output=True,text=True,timeout=120);elapsed=time.monotonic()-t;print('actual original source import',imp,'actual native checks',elapsed,'exit',r.returncode,r.stdout[-4000:],r.stderr[-4000:],flush=True);assert out.exists()
for x in s['original_native_runtime_pins']:assert sha((root/x['native_project_path']).read_bytes())==x['sha256']
assert sha((root/g['native_project_path']).read_bytes())==g['sha256']
d=json.loads(out.read_text());d['actual_cold_original_source_import_seconds']=imp;d['actual_native_geometry_test_seconds']=elapsed;d['actual_native_exit']=r.returncode;d['native_stderr']=r.stderr;d['actual_original_local_exact_runtime_paths']=len(s['original_native_runtime_pins']);d['actual_original_grid_sha256']=g['sha256'];(P/'proof/actual-native-rounded-cluster.json').write_text(json.dumps(d,indent=2)+'\n');Path(os.environ['THORNMEAD_HOST_RESULT']).write_text(str(root)+'\n');print('actual',d['count'],len(d['failed']),flush=True)
