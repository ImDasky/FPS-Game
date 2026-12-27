"""Run two separate fresh Godot validations on the authored revision; never touch the live game or main."""
from pathlib import Path
import json,hashlib,sys,os,subprocess,shutil
r1,r2,r3,ha,hb=map(lambda x:Path(x).resolve(),sys.argv[1:6]);env=dict(os.environ,GODOT_SILENCE_ROOT_WARNING='1',PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1')
for label,host in [('first',ha),('relocated',hb)]:
 subprocess.run([sys.executable,str(r3/'source/stage_native.py'),str(r3),str(host)],check=True,env=env)
 shutil.copyfile(r3/'source/capture_native.gd',host/'capture_native.gd');shutil.copyfile(r2/'source/verify_actual_joins.gd',host/'verify_actual_joins.gd')
 if label=='first':
  r=subprocess.run(['godot','--headless','--path',str(host),'--script','res://capture_native.gd'],capture_output=True,text=True,env=env,timeout=120);print(r.stdout[-130:]);assert r.returncode==0,(r.stdout[-1000:],r.stderr[-1000:])
  tr=json.loads((host/'native-capture/transfer.json').read_text());assert not tr['failures'] and all(t['all_level0_RGB8_bytes_equal'] for t in tr['textures'])
  shutil.copyfile(host/'native-capture/transfer.json',r3/'evidence/native-transfer.json')
 b=subprocess.run(['godot','--headless','--path',str(host),'--script','res://verify_actual_joins.gd'],capture_output=True,text=True,env=env,timeout=120);print(b.stdout[-150:]);assert b.returncode==0
 join=json.loads((host/'actual-native-joins.json').read_text());assert join['groups_passing']==8 and not join['failures']
 shutil.copyfile(host/'actual-native-joins.json',r3/'evidence'/('native-'+label+'-joins.json'));shutil.copyfile(host/'native-observed.json',r3/'evidence'/('native-'+label+'.json'))
print('two clean native hosts, no framebuffer or full target game',flush=True)

