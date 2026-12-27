from pathlib import Path
import os,shutil,subprocess,sys,json
base=Path(sys.argv[1]).resolve();r2=Path(sys.argv[2]).resolve();overlay=Path(sys.argv[3]).resolve();oldhost=Path(sys.argv[4]).resolve();host=Path(sys.argv[5]).resolve()
for d in ['production','source','evidence']:
 (overlay/d).mkdir(exist_ok=True,parents=True)
 for f in (base/d).iterdir():
  if f.is_file():shutil.copyfile(f,overlay/d/f.name)
 for f in (r2/d).iterdir():
  if f.is_file():shutil.copyfile(f,overlay/d/f.name)
subprocess.run([sys.executable,str(overlay/'source/stage_native.py'),str(overlay),str(host)],check=True)
env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1')
for project in [oldhost,host]:
 shutil.copyfile(r2/'source/verify_actual_joins.gd',project/'verify_actual_joins.gd')
 p=subprocess.run(['godot','--headless','--path',str(project),'--script','res://verify_actual_joins.gd'],capture_output=True,text=True,env=env,timeout=120)
 assert p.returncode==0,(p.stdout,p.stderr);print(p.stdout[-300:])
 ob=json.loads((project/'actual-native-joins.json').read_text());label='inherited-r1-rejection' if project==oldhost else 'r2-native-mixed-joins'
 (r2/'evidence'/(label+'.json')).write_text(json.dumps(ob,indent=2)+'\n')
 if project==oldhost:assert ob['groups_passing']==4 and len(ob['failures'])==4
 else:assert ob['groups_passing']==8 and not ob['failures'];shutil.copyfile(project/'native-observed.json',r2/'evidence/r2-native-core.json')
shutil.copyfile(base/'source/capture_native.gd',host/'capture_native.gd')
r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://capture_native.gd'],capture_output=True,text=True,env=env,timeout=120);assert r.returncode==0,(r.stdout,r.stderr);shutil.copyfile(host/'native-capture/transfer.json',r2/'evidence/r2-native-transfer.json')

