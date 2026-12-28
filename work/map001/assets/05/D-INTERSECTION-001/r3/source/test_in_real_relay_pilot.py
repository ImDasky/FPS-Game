"""Read the exact small licensed branch pilot into isolated scratch, not a substitute project. Preserve every original byte, prove startup and exercise actual unmodified established controller plus Calver."""
from pathlib import Path
import sys,subprocess,argparse,shutil,json,hashlib,tarfile,io
p=argparse.ArgumentParser()
for k in ['repo','host','r1','r3','foundation']:p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--commit',required=True);a=p.parse_args();h=a.host;h.mkdir(parents=True,exist_ok=False);ev=a.r3/'evidence'
def run(args,log):
 t=subprocess.run(args,capture_output=True,text=True);out=t.stdout+t.stderr;(ev/log).write_text(out);assert t.returncode==0 and 'ERROR:'not in out,(t.returncode,log,out[-1100:]);return out
tar=subprocess.check_output(['git','-C',str(a.repo),'archive',a.commit+':work/godot/relay-pilot']);hashes={}
with tarfile.open(fileobj=io.BytesIO(tar))as t:
 for x in t:
  if not x.isfile():continue
  target=h/x.name;assert '..'not in Path(x.name).parts and not Path(x.name).is_absolute();target.parent.mkdir(parents=True,exist_ok=True);v=t.extractfile(x).read();assert not v.startswith(b'version https://git-lfs.github.com/');target.write_bytes(v);hashes[x.name]=hashlib.sha256(v).hexdigest()
assert len(hashes)==44
fresh=h.parent/(h.name+'-staged-addition');run([sys.executable,str(a.r1/'source/stage_host.py'),'--foundation',str(a.foundation),'--src',str(a.r1),'--host',str(fresh)],'project-stage.log')
for f in (a.r3/'production').glob('CalverYard*.glb'):shutil.copyfile(f,fresh/'calver'/f.name)
for f in fresh.rglob('*'):
 if not f.is_file():continue
 rel=f.relative_to(fresh)
 if str(rel)=='project.godot' or not(rel.parts[0]in ['textures','calver']or f.suffix in ['.tscn','.tres','.glb']or f.name in ['curb_lod.gd','sidewalk_lod.gd','road_lod.gd']):continue
 dest=h/rel;assert not dest.exists(),dest;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(f,dest)
f=a.r3/'tests/drive_project_relay_player.gd';shutil.copyfile(f,h/f.name)
run(['godot','--headless','--editor','--path',str(h),'--import'],'existing-pilot-import.log')
smoke=run(['godot','--headless','--path',str(h),'--','--pilot-smoke'],'existing-pilot-main-smoke.log');smoke=json.loads(next(s.split(' ',1)[1]for s in smoke.splitlines()if s.startswith('RELAY_PILOT_SMOKE ')));assert smoke['grounded']and smoke['valid_view']
proof=run(['godot','--headless','--path',str(h),'--script','res://drive_project_relay_player.gd'],'existing-pilot-real-player.log');proof=json.loads(next(s.split(' ',1)[1]for s in proof.splitlines()if s.startswith('CALVER_PROJECT_CONTROLLER ')));assert not proof['failures']
assert all(hashlib.sha256((h/n).read_bytes()).hexdigest()==v for n,v in hashes.items())
j={'id':'D-INTERSECTION-001 R3','immutable_repository_revision':a.commit,'reference_tree':'work/godot/relay-pilot','all_original_44_project_files_sha256_unchanged':True,'project_and_controller_body_pins':{k:hashes[k]for k in ['project.godot','player/relay_player.gd','player/relay_player.tscn','pilot/relay_pilot.tscn']},'original_main_scene_grounded_smoke':smoke,'actual_existing_relay_player_on_new_asset':proof,'no_repository_write':True};out=ev/'production-repository-controller-on-native-calver.json';out.write_text(json.dumps(j,indent=2)+'\n');print('Actual project controller',sum(r['production_step_ticks']for r in proof['runs']),len(proof['runs']))
