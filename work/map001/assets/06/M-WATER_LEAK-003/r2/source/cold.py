import tempfile,os,shutil,json,subprocess
from pathlib import Path
r=Path(__file__).resolve().parents[1]
for tag,base in [('primary','work/map001/vfx'),('relocated','different/subtree/assets')]:
 with tempfile.TemporaryDirectory() as td:
  h=Path(td);shutil.copytree(r.parent/'r1/production',h/base/'r1/production');shutil.copytree(r/'production',h/base/'r2/production');shutil.copy(r/'inspection/probe.gd',h/'verify.gd')
  (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Calder surface overlay"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  e=os.environ.copy();e.update({'CALDER_ROOT':'res://'+base+'/r2','CALDER_OUT':str(r/'evidence'/(tag+'-native.json'))})
  for k in ['CACHE','CONFIG','RUNTIME','DATA']:
   d=h/k;d.mkdir(0o700);e['XDG_'+k+('_DIR' if k=='RUNTIME' else '_HOME')]=str(d)
  for opt in [['--editor','--import'],['--script','res://verify.gd','--quit-after','90']]:
   z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',td,*opt],env=e,capture_output=True,text=True,timeout=90);log=z.stdout+z.stderr
   if z.returncode or 'ERROR:' in log:raise RuntimeError(log[-6000:])
  j=json.loads(Path(e['CALDER_OUT']).read_text());assert not j['failures'];print(tag,j['checks'],flush=True)
