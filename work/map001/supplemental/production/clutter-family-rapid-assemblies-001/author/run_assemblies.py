"""Actual canonical source-native draft validation. No test fixture source files duplicated into repo; existing component+receiver exact input body identities are independently pinned."""
from pathlib import Path
import json,os,shutil,subprocess,time,hashlib
P=Path(__file__).resolve().parents[1];scratch=Path(os.environ['RAPID_ASSEMBLY_SCRATCH']);fixture=json.loads((scratch/'native-host.json').read_text());root=Path(fixture['root']);home=Path(fixture['home']);pins=json.loads((P/'author/source-pins.json').read_text());assets=P.parents[2]/'assets';sha=lambda b:hashlib.sha256(b).hexdigest();cfg=json.loads((P/'proof/layout-summary.json').read_text())
def verify_inputs():
 sidecar_updates=[]
 for r in pins['source_body_pins']:
  b=(root/r['repository_destination']).read_bytes()
  if r['repository_destination'].endswith('.import') and (sha(b)!=r['sha256'] or len(b)!=r['bytes']):
   # Godot's import pass updates only the disposable fixture sidecar metadata, not original raw asset content. Preserve and disclose both hashes.
   src=r['repository_destination'].removesuffix('.import');assert ('source_file=\"res://'+src+'\"') in b.decode();row=next(x for x in pins['source_body_pins'] if x['repository_destination']==src);assert sha((root/src).read_bytes())==row['sha256'];sidecar_updates.append({'path':r['repository_destination'],'original_exact_staged_sha256':r['sha256'],'generated_fixture_local_sidecar_sha256':sha(b),'original_bytes':r['bytes'],'generated_fixture_bytes':len(b),'raw_source_body_still_exact':True})
  else:assert sha(b)==r['sha256']and len(b)==r['bytes']

 for r in pins['exact_receiver_source_pins']:
  dst=r['fixture'].replace('threshold/','host/',1)if r['fixture'].startswith('threshold/')else r['fixture'].removeprefix('donors/');b=(root/dst).read_bytes();assert sha(b)==r['sha256']and len(b)==r['bytes']
 return sidecar_updates
fixture_sidecar_updates=verify_inputs()
for a in cfg['assets']:
 aid=a['asset_id'];f=assets/'04'/aid/'r1-family-draft/production'/(aid+'.tscn');b=f.read_bytes();assert sha(b)==a['actual_new_scene_sha256'];target=root/a['canonical_scene_path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
shutil.copyfile(P/'proof/layout-summary.json',root/'assembled-layouts.json');shutil.copyfile(scratch/'actual-native-original-hulls.json',root/'source-native-hulls.json');shutil.copyfile(P/'author/verify_assemblies.gd',root/'verify_assemblies.gd');out=scratch/'actual-native-assembled-family.json';env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',RAPID_ASSEMBLY_RESULT=str(out));start=time.perf_counter();r=subprocess.run(['godot','--headless','--path',str(root),'--script','res://verify_assemblies.gd'],env=env,capture_output=True,text=True,timeout=240);elapsed=time.perf_counter()-start;print('actual validation',r.returncode,'seconds',elapsed,r.stdout[-3000:],r.stderr[-3000:],flush=True);assert fixture_sidecar_updates==verify_inputs()
if not out.exists():raise RuntimeError('Native batch failed before measured asset outputs')
b=out.read_bytes();d=json.loads(b);(P/'proof/actual-native-family-assemblies.json').write_text(json.dumps(d,indent=2)+'\n');(P/'proof/production-measurement.json').write_text(json.dumps({'scope':'Observed actual native source import and source-hull export, one native validation run for three distinct real scene recipes. No measured artist/AAA/render production speed extrapolation. No optics. Actual source/receiver raw inputs unchanged pre/post.','original_source_import_seconds':fixture['actual_original_import_wall_seconds'],'original_native_source_hull_export_seconds':fixture['actual_native_source_hull_export_wall_seconds'],'actual_assembled_three_recipe_validation_seconds':elapsed,'actual_native_exit':r.returncode,'raw_actual_native_assembled_report_sha256':sha(b),'actual_checks':d['actual_family_checks_total'],'actual_failed_checks':d['actual_family_failed_count'],'actual_source_component_body_count':len(pins['source_body_pins']),'fixture_only_generated_import_sidecar_updates':fixture_sidecar_updates,'actual_existing_receiver_body_count':len(pins['exact_receiver_source_pins']),'actual_three_recipe_count':len(d['assets']),'actual_stderr':r.stderr[-3000:]},indent=2)+'\n')
