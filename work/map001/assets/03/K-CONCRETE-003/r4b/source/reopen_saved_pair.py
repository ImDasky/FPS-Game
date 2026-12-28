"""Reopen the exact frozen A and B runtime trees in a new Godot project, without changing either delivered input.
Usage: python reopen_saved_pair.py <R3_dir> <R4b_dir> <nonexistent_output_directory>. No supplier downloads or prior .godot cache needed."""
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,sys
A,B,target=map(lambda s:Path(s).resolve(),sys.argv[1:4]);target.mkdir(exist_ok=False,parents=True);host=target/'cold-project';host.mkdir()
def h(f):return hashlib.sha256(f.read_bytes()).hexdigest()
allowed={'.import','.tscn','.tres','.obj','.png','.mtl'}
source={};copies={};uids={}
for code,fr in [('A',A),('B',B)]:
 dst=host/'Map001/Materials'/('K-CONCRETE-003' if code=='A' else 'K-CONCRETE-003-B');dst.mkdir(parents=True)
 for f in sorted((fr/'production').iterdir()):
  if not f.is_file() or f.suffix not in allowed:continue
  g=dst/f.name;shutil.copyfile(f,g);key=code+'/'+f.name;source[key]={'sha256':h(f),'bytes':f.stat().st_size};copies[key]=(f,g)
  if f.suffix=='.import':
   uid=re.search(r'^uid="([^"]+)"',f.read_text(),re.M);assert uid,key;v=uid.group(1);assert v not in uids,(key,uids.get(v));uids[v]=key
(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Held original 1.536 m panel span portable re-open"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
for s in ['verify_two_distinct.gd','verify_pair_scene.gd']:shutil.copyfile(B/'source'/s,host/s)
env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CACHE_HOME=str(target/'cache'),XDG_DATA_HOME=str(target/'data'),XDG_CONFIG_HOME=str(target/'config'));assert not(host/'.godot').exists()
def run(k,args):
 q=subprocess.run(['godot','--headless','--path',str(host),*args],capture_output=True,text=True,env=env,timeout=240);(target/(k+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and 'SCRIPT ERROR' not in q.stderr and 'ERROR:' not in q.stderr,(k,(q.stdout+q.stderr)[-1200:])
run('import',['--editor','--import']);run('verify-contacts',['--script','res://verify_two_distinct.gd']);run('verify-scene',['--script','res://verify_pair_scene.gd'])
change=[k for k,(f,g) in copies.items() if h(f)!=source[k]['sha256'] or h(g)!=source[k]['sha256']]
a=json.loads((host/'two-distinct-native.json').read_text());b=json.loads((host/'verified-actual-pair-prefab.json').read_text());assert not a['errors'] and not b['errors'] and not change,change
assert a['total_true_native_shared_edge_stations']==32784 and a['changed_native_base_rgb_sites']==2222909 and a['distinct_native_near_position_buffers'] and b['two_native_child_prefabs']==2
result={'scope':'All actual saved release-candidate source runtime and import sidecar files were copied unchanged into an empty Godot host, including ten original A and ten independently generated B native .import files. Local source hashes and copied bytes were identical after cold import and both tests. This is not proof of source-control remote custody, whole map integration, rendered GPUs or performance.','asset':'K-CONCRETE-003 Serrin held paired variation','engine':a['engine'],'input_file_count':len(source),'input_bytes':sum(v['bytes'] for v in source.values()),'original_distinct_resource_uids':len(uids),'source_and_working_copies_changed':change,'mixed_order_axis_lod_pairs':len(a['pairs']),'native_real_joint_sites':a['total_true_native_shared_edge_stations'],'all_wrong_seams_rejected':sum(x['one_mm_shift_rejected_stations'] for x in a['pairs']),'seam_plane_max_mm':max(x['max_out_of_plane_gap_mm'] for x in a['pairs']),'source_pigment_sites_changed':a['changed_native_base_rgb_sites'],'pair_prefab':b,'input_files':source}
(target/'cold-identical-body-readback.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['scope','input_files','pair_prefab']},flush=True)
