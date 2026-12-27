"""Joint root: no overwrites, no reused B resource UIDs, no test inside the original game tree."""
from pathlib import Path
import json,os,subprocess,shutil,sys,hashlib,re
root=Path(__file__).resolve().parents[1];a=Path(sys.argv[1]).resolve();host=Path(sys.argv[2]).resolve();host.mkdir(exist_ok=False);A=host/'Map001/Materials/K-CONCRETE-003';B=host/'Map001/Materials/K-CONCRETE-003-B'
for src,dst,sidecars in [(a/'production',A,True),(root/'production',B,False)]:
 dst.mkdir(parents=True)
 for f in src.glob('*'):
  if f.is_file() and (sidecars or not f.name.endswith('.import')):shutil.copyfile(f,dst/f.name)
(host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Map001 actual two-panel variation and seam audit"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
for v in ['A','B']:
 script=(a/'source/capture_native.gd').read_text();assert 'res://native-capture/' in script;script=script.replace('res://native-capture/','res://capture-'+v+'/');script=script.replace('res://Map001/Materials/K-CONCRETE-003/','res://Map001/Materials/K-CONCRETE-003-B/') if v=='B' else script
 # Per script the above directory literal is a single canonical destination for both geometry and decoded texture proof.
 (host/('capture_'+v+'.gd')).write_text(script)
shutil.copyfile(root/'source/verify_two_distinct.gd',host/'verify_pair.gd')
env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CACHE_HOME=str(host/'private-cache'),XDG_CONFIG_HOME=str(host/'private-config'),XDG_DATA_HOME=str(host/'private-data'))
def run(k,flags):
 q=subprocess.run(['godot','--headless','--path',str(host),*flags],env=env,capture_output=True,text=True,timeout=210);(host/(k+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and 'SCRIPT ERROR' not in q.stderr and 'ERROR:' not in q.stderr,(k,q.returncode,(q.stdout+q.stderr)[-900:])
run('cold-import',['--editor','--import'])
for f in B.glob('*.import'):
 s=f.read_text();s2=s
 if f.name.endswith('.png.import'):
  s2=s2.replace('mipmaps/generate=false','mipmaps/generate=true');assert 'mipmaps/generate=true' in s2
 elif f.name.endswith('.obj.import'):
  s2=s2.replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true')
  assert 'generate_lods=false' in s2 and 'force_disable_mesh_compression=true' in s2
 if s!=s2:f.write_text(s2)
run('corrected-import',['--editor','--import'])
for v in ['A','B']:
 run('native-capture-'+v,['--script','res://capture_'+v+'.gd']);s=host/('capture-'+v)/'transfer.json';q=json.loads(s.read_text());assert not q['failures'];shutil.copyfile(s,root/'evidence'/('native-source-transfer-'+v+'.json'))
run('joined-proof',['--script','res://verify_pair.gd']);js=json.loads((host/'two-distinct-native.json').read_text());assert js['total_true_native_shared_edge_stations']==32784 and not js['errors'];shutil.copyfile(host/'two-distinct-native.json',root/'evidence/native-mixed-pair.json')
for f in B.glob('*.import'):shutil.copyfile(f,root/'production'/f.name)
print('primary/secondary native: ',js['changed_native_base_rgb_sites'],js['native_base_sites'],js['total_true_native_shared_edge_stations'],max(x['max_out_of_plane_gap_mm'] for x in js['pairs']),flush=True)
