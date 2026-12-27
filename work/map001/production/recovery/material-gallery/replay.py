"""Rebuild the ten-surface Godot diagnostic gallery from pinned Map001 repository bodies.
Usage: python3 replay.py REPO_ROOT NEW_EMPTY_OUTPUT_DIRECTORY [--render]
Never writes inside REPO_ROOT, copies only this pinned fixture's 60 actual inputs.
"""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('repo',type=Path);p.add_argument('output',type=Path);p.add_argument('--render',action='store_true');a=p.parse_args()
home=Path(__file__).resolve().parent;repo=a.repo.resolve(strict=True);out=a.output.resolve()
if out==repo or repo in out.parents:sys.exit('Choose a detached output outside the repository.')
if out.exists() and any(out.iterdir()):sys.exit('Replay only into a new or empty directory.')
pins=json.loads((home/'replay-input-pins.json').read_text());assert len(pins)==60
# Fail before creating any output when some of the exact project inputs are unpushed.
for rel,s in pins.items():
 src=(repo/s['repo']).resolve()
 if not src.is_file() or src.stat().st_size!=s['bytes'] or hashlib.sha256(src.read_bytes()).hexdigest()!=s['sha256']:sys.exit('Missing or different pinned file: '+s['repo'])
out.mkdir(exist_ok=True,parents=True);host=out/'native';host.mkdir();(host/'textures').mkdir()
for rel,s in pins.items():shutil.copyfile(repo/s['repo'],host/rel)
for src,dst in [('source-project.godot','project.godot'),('foundation_expected.json','foundation_expected.json'),('joint_original_probe.gd','joint_original_probe.gd'),('build_native_gallery.gd','build_native_gallery.gd')]:shutil.copyfile(home/src,host/dst)
env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',XDG_CACHE_HOME=str(out/'private-cache'),XDG_CONFIG_HOME=str(out/'private-config'),XDG_DATA_HOME=str(out/'private-data'))
for k,flags in [('import',['--editor','--import']),('map-binding',['--script','res://joint_original_probe.gd']),('gallery',['--script','res://build_native_gallery.gd'])]:
 q=subprocess.run(['godot','--headless','--path',str(host),*flags],capture_output=True,text=True,env=env,timeout=300);(out/(k+'.log')).write_text(q.stdout+q.stderr)
 if q.returncode or 'SCRIPT ERROR' in q.stderr or 'ERROR:' in q.stderr:sys.exit(k+' failed; read '+str(out/(k+'.log')))
proof=json.loads((host/'observed-six.json').read_text());panels=json.loads((host/'native-material-panels/panels.json').read_text())
assert not proof['errors'] and len(proof['materials'])==panels['native_reopened_mesh_materials']==10 and proof['unique_sampled_texture_uids']==42
assert sum(z['level0_rgba8_bytes'] for m in proof['materials'] for z in m['native_slots'])==671219712
print('Verified ten Godot materials, 42 inputs, 671219712 decoded RGBA8 level-zero bytes and ten reopened gallery meshes.',flush=True)
if a.render:subprocess.run(['blender','-b','-noaudio','--python',str(home/'render_actual_gallery.py'),'--',str(host),str(out/'renders')],env=env,check=True,timeout=600)
