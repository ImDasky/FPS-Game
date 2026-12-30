"""Use the exact retained local-source map, import once, then time equivalent single-vs-batch geometry checks in AB/BA order. No new assets, no visual or import throughput claim."""
from pathlib import Path
import json,os,hashlib,shutil,tempfile,subprocess,time
P=Path(__file__).resolve().parents[1];pins=json.loads((P/'author/source-pins.json').read_text());profile=json.loads((P/'author/family-profile.json').read_text());source=json.loads(Path(os.environ['FAMILY_PROFILE_SOURCE_MAP']).read_text());scratch=Path(os.environ['FAMILY_PROFILE_SCRATCH']);scratch.mkdir(parents=True,exist_ok=True);sha=lambda b:hashlib.sha256(b).hexdigest()
root=Path(tempfile.mkdtemp(prefix='civic-family-geometry-'));home=root/'home';home.mkdir();(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Original civic family native geometry batch"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
for r in pins['files']:
 f=Path(source[r['fixture_path']]);body=f.read_bytes();assert len(body)==r['bytes']and sha(body)==r['sha256']
 if r['git_blob']:assert hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==r['git_blob']
 p=root/r['fixture_path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
shutil.copyfile(P/'author/geometry_batch.gd',root/'geometry_batch.gd');shutil.copyfile(P/'author/family-profile.json',root/'family-profile.json')
env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1');start=time.perf_counter();r=subprocess.run(['godot','--headless','--path',str(root),'--editor','--import','--quit'],env=env,capture_output=True,text=True,timeout=240);import_sec=time.perf_counter()-start;assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,(r.stdout+r.stderr)[-3000:]);
print('exact source import prerequisite',round(import_sec,3),flush=True);runs=[];cases=[];assets=[a['asset_id']for a in profile['assets']]
# Both modes use exactly the same verified imported host/cache; startup comparison measured in both orders.
for cycle,order in [(1,['singles','batch']),(2,['batch','singles'])]:
 for mode in order:
  for selected in assets if mode=='singles'else ['']:
   file=scratch/f'{cycle}-{mode}-{selected or "all"}.json';start=time.perf_counter();r=subprocess.run(['godot','--headless','--path',str(root),'--script','res://geometry_batch.gd'],env=env|{'FAMILY_PROFILE_SELECTED':selected,'FAMILY_PROFILE_RESULT':str(file)},capture_output=True,text=True,timeout=180);seconds=time.perf_counter()-start
   if not file.exists():raise RuntimeError((r.returncode,r.stdout[-2000:],r.stderr[-2000:]))
   j=json.loads(file.read_text());runs.append({'cycle':cycle,'mode':mode,'selected':selected or 'all','wall_seconds':seconds,'result_file':file.name,'exit_status':r.returncode,'asset_checks_total':j['asset_checks_total'],'failed_total':j['failed_total'],'distinct_geometry_signatures_count':j['actual_different_geometry_signatures'],'actual_result_sha256':sha(file.read_bytes())});cases.append(j); print(cycle,mode,selected or 'all',r.returncode,j['asset_checks_total'],j['failed_total'],round(seconds,3),flush=True)
   if 'ERROR:'in r.stderr:raise RuntimeError(r.stderr[-3000:])
# Remove elapsed counter only; every actual observation, candidate/reference shape digest, UV debt and pass/fail must match.
for a in assets:
 records=[j['assets'][a]for j in cases if a in j['assets']];assert len(records)==4
 stripped=[{k:v for k,v in r.items()if k!='elapsed_us'}for r in records];assert all(v==stripped[0]for v in stripped),a
canonical=next(j for j in cases if len(j['assets'])==3);(P/'proof/native-geometry-batch.json').write_text(json.dumps(canonical,indent=2)+'\n')
cycles=[]
for c in [1,2]:
 single=sum(r['wall_seconds']for r in runs if r['cycle']==c and r['mode']=='singles');batch=sum(r['wall_seconds']for r in runs if r['cycle']==c and r['mode']=='batch');cycles.append({'cycle':c,'singles_wall_seconds':single,'batch_wall_seconds':batch,'observed_batch_vs_singles_wall_ratio':batch/single,'same_asset_output_exact_except_timing':True,'asset_count':3})
result={'scope':'Measured same exact imported source host/cache, cold process startups and native geometry validation; source import prerequisite measured separately, not a demonstrated cold import speedup. Same helper/asset results and individual checks; no visual, target GPU or specialized receiver claim.','engine':canonical['engine'],'exact_source_fixture_path_count':len(pins['files']),'exact_source_fixture_bytes':sum(r['bytes']for r in pins['files']),'single_fixture_import_prereq_wall_sec':import_sec,'run_observations':runs,'cycles':cycles,'actual_all_single_and_batch_per_asset_data_exact_except_timing':True,'actual_candidate_geometry_checks_per_family':canonical['asset_checks_total'],'actual_candidate_geometry_fails_per_family':canonical['failed_total'],'actual_distinct_geometry_signatures_count':canonical['actual_different_geometry_signatures'],'quality_debt_records':{k:v['quality_debt']for k,v in canonical['assets'].items()},'other_specialized_receiver_art_lod_transition_gates_required':'Existing exact individual wall/grade receiver tests, direct registered socket joins, LOD silhouette/performance and visual QA are not replaced by this batch utility.'};(P/'proof/observed-throughput.json').write_text(json.dumps(result,indent=2)+'\n');assert all(not r['failed_total'] for r in runs),[(r['selected'],r['failed_total'])for r in runs]
