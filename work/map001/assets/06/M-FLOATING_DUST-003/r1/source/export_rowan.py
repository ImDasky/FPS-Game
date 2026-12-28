"""Produce transient CPU rendering arrays from unchanged exact pinned native floor. Pass source .res and output JSON path. No duplicate production donor."""
from pathlib import Path
import sys,hashlib,subprocess,tempfile,os,shutil
r=Path(__file__).resolve().parents[1];orig=Path(sys.argv[1]);out=Path(sys.argv[2]).resolve();assert hashlib.sha256(orig.read_bytes()).hexdigest()=='cb062337c33450758cc68e83b318b8720351baa72b7aa48f85053025e25407a5'
with tempfile.TemporaryDirectory() as t:
 h=Path(t);shutil.copyfile(orig,h/'near-original.res');shutil.copyfile(r/'source/export_rowan.gd',h/'export.gd');(h/'project.godot').write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');env=os.environ.copy()
 for k in ['CACHE','CONFIG','DATA','RUNTIME']:
  p=h/('private-'+k);p.mkdir(0o700);env['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(p)
 env['ROWAN_CPU']=str(out);q=subprocess.run(['godot','--headless','--path',str(h),'--script','res://export.gd','--quit-after','100'],env=env,capture_output=True,text=True,timeout=60);s=q.stdout+q.stderr
 if q.returncode or 'ERROR:'in s:raise RuntimeError(s[-4500:])
 print(s.strip(),out.stat().st_size)
