"""Author from the original native floor and produce the actual native ArrayMesh. No LFS/direct Git."""
from pathlib import Path
import sys,hashlib,subprocess,os,tempfile,shutil
r=Path(__file__).resolve().parents[1];orig=Path(sys.argv[1]);assert hashlib.sha256(orig.read_bytes()).hexdigest()=='cb062337c33450758cc68e83b318b8720351baa72b7aa48f85053025e25407a5'
with tempfile.TemporaryDirectory() as t:
 h=Path(t);shutil.copyfile(orig,h/'near-original.res');shutil.copyfile(r/'source/build.gd',h/'build.gd')
 (h/'project.godot').write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
 env=os.environ.copy()
 for k in ['DATA','CONFIG','CACHE','RUNTIME']:
  x=h/('private-'+k);x.mkdir(0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(x)
 env['TERN_SRC']=str(r/'source/registered-mote-origins.json')
 q=subprocess.run(['godot','--headless','--path',str(h),'--script','res://build.gd'],env=env,capture_output=True,text=True,timeout=60);s=q.stdout+q.stderr
 if q.returncode or 'ERROR:' in s:raise RuntimeError(s[-3800:])
 print(s);shutil.copyfile(h/'settled.res',r/'production/SM_URB_TernwellDustQuads_003.res')
