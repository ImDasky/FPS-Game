"""Reopen the unchanged registered donor independently of author_surface.py. Supply original near OBJ path."""
from pathlib import Path
import json,sys,tempfile,shutil,subprocess,os,hashlib
r=Path(__file__).resolve().parents[1];src=Path(sys.argv[1]).resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest()=='1fa166b0211c1be06e2059cd4a157339367a27f804380267852cbfeaa65b6607'
with tempfile.TemporaryDirectory() as t:
 h=Path(t);obj_name='assets/map001/architecture/A-WALL-006/'+src.name;obj=h/obj_name;obj.parent.mkdir(parents=True);shutil.copyfile(src,obj);shutil.copyfile(r/'inspection/receiver-authoritative.import.txt',Path(str(obj)+'.import'));shutil.copyfile(r/'production/SM_URB_RillwellContactSheet_002.res',h/'actual_effect.res');shutil.copyfile(r/'inspection/verify_receiver.gd',h/'receiver.gd')
 (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Registered independent receiver cold test"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
 env=os.environ.copy()
 for k in ('CACHE','CONFIG','DATA','RUNTIME'):
  f=h/('private-'+k);f.mkdir(0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(f)
 env|={'RILL_OBJ':'res://'+obj_name,'RILL_JSON':str(r/'source/registered-surface.json'),'RILL_OUT':str(r/'evidence/native-receiver-contacts.json'),'RILL_ARRAYS':str(h/'receiver-arrays.json')}
 for args in [['--editor','--import'],['--script','res://receiver.gd','--quit-after','40']]:
  q=subprocess.run(['godot','--headless','--path',str(h),*args],env=env,capture_output=True,text=True,timeout=60);s=q.stdout+q.stderr
  if q.returncode or 'ERROR:' in s:print(s[-5500:]);sys.exit(2)
 subprocess.run([sys.executable,str(r/'source/verify_render_arrays.py'),str(h/'receiver-arrays.json')],check=True)
 print(Path(env['RILL_OUT']).read_text())
